package app.hands.device

import android.accessibilityservice.AccessibilityService
import android.content.Context
import android.graphics.BitmapFactory
import android.graphics.PointF
import android.media.ExifInterface
import android.media.MediaScannerConnection
import android.os.BatteryManager
import android.os.Build
import android.os.Environment
import android.view.WindowManager
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.withContext
import java.io.File
import java.util.Locale
import kotlin.coroutines.coroutineContext
import kotlin.math.min

/** [DeviceApi] backed by the real accessibility engine. */
class AndroidDevice(
    private val app: Context,
    private val config: DeviceConfig,
    private val recorder: RecorderApi,
    private val labels: GestureLabels = GestureLabels(),
    private val feed: TouchFeed? = null,
) : DeviceApi {

    private class Engine(val svc: HandsAccessibilityService, labels: GestureLabels, indicators: () -> Boolean, keepHandsKeyboard: () -> Boolean) {
        val overlay: TouchOverlay = svc.overlay ?: TouchOverlay(svc)
        val gestures = Gestures(svc, overlay, indicators, labels)
        val capture = ScreenCapture(svc, overlay)
        val tree = UiTree(svc)
        val text = TextInput(svc) { keepHandsKeyboard() }
    }

    @Volatile private var engine: Engine? = null
    @Volatile private var stickyMaxSide: Int? = null

    private val apps by lazy { Apps(app) }
    private val files by lazy {
        FileOps(
            guard = PathGuard(Environment.getExternalStorageDirectory()),
            hasPermission = { Environment.isExternalStorageManager() },
            scan = { paths -> runCatching { MediaScannerConnection.scanFile(app, paths.toTypedArray(), null, null) } },
            imageMeta = ::readImageMeta,
        )
    }

    private fun eng(): Engine {
        val svc = HandsAccessibilityService.instance.value ?: throw DeviceException(A11Y_OFF_MESSAGE)
        val e = engine
        if (e != null && e.svc === svc) return e
        return Engine(svc, labels, { config.touchIndicators && HandsAccessibilityService.indicatorsWanted }, { config.keepHandsKeyboard }).also { engine = it }
    }

    private fun mapper(e: Engine, maxSide: Int? = null): CoordMapper {
        val wm = e.svc.getSystemService(Context.WINDOW_SERVICE) as WindowManager
        val b = wm.currentWindowMetrics.bounds
        return CoordMapper(b.width(), b.height(), maxSide ?: stickyMaxSide ?: config.maxSide)
    }

    private suspend inline fun gest(block: () -> Unit) {
        val t = coroutineContext[CallTiming]
        val t0 = android.os.SystemClock.elapsedRealtime()
        try { block() } finally { t?.let { it.gestureMs += android.os.SystemClock.elapsedRealtime() - t0 } }
    }

    /** Honours the per-call [SettleContext] (`settle: none`, shorter quiet window inside `batch`). */
    private suspend fun after(e: Engine, what: String, floorQuiet: Long = 0, max: Long = SettleContext.DEFAULT_MAX_MS): ActionOutcome {
        val ctx = coroutineContext[SettleContext]
        if (ctx?.mode == SettleMode.None) return ActionOutcome("$what. Settle skipped (settle=none).")
        val quiet = maxOf(ctx?.quietMs ?: SettleContext.DEFAULT_QUIET_MS, floorQuiet)
        val max = ctx?.maxMs ?: max
        val t0 = android.os.SystemClock.elapsedRealtime()
        val settled = e.svc.awaitSettled(quiet, max)
        coroutineContext[CallTiming]?.let { it.settleMs += android.os.SystemClock.elapsedRealtime() - t0 }
        val pkg = e.svc.foregroundPackage() ?: "unknown"
        return ActionOutcome("$what. UI settled: $settled. Foreground app: $pkg.")
    }

    private fun fmt(v: Double) = v.toInt().toString()

    // ------------------------------------------------------------- observation

    override suspend fun deviceInfo(): String {
        val e = eng()
        val m = mapper(e)
        val bm = app.getSystemService(Context.BATTERY_SERVICE) as BatteryManager
        val battery = bm.getIntProperty(BatteryManager.BATTERY_PROPERTY_CAPACITY)
        // Service.getDisplay() throws on API 30+ (a service is not a visual context); ask DisplayManager.
        val rot = (app.getSystemService(Context.DISPLAY_SERVICE) as android.hardware.display.DisplayManager)
            .getDisplay(android.view.Display.DEFAULT_DISPLAY)?.rotation ?: 0
        return buildString {
            appendLine("Device: ${Build.MANUFACTURER} ${Build.MODEL}, Android ${Build.VERSION.RELEASE} (API ${Build.VERSION.SDK_INT})")
            appendLine("Screen: ${m.screenW}x${m.screenH} px, rotation ${rot * 90}°, locale ${Locale.getDefault().toLanguageTag()}")
            appendLine(m.description)
            appendLine("Foreground app: ${e.svc.foregroundPackage() ?: "unknown"}")
            appendLine("Battery: $battery%")
            appendLine("File access: ${if (Environment.isExternalStorageManager()) "granted" else "not granted (file tools disabled)"}")
            append("Touch indicators: ${if (config.touchIndicators) "on" else "off"}")
        }
    }

    override suspend fun screenshot(options: ShotOptions): Screenshot {
        val e = eng()
        options.maxSide?.let { stickyMaxSide = it.coerceIn(320, 4000) }
        return e.capture.capture(mapper(e), options).also { shot -> coroutineContext[CallTiming]?.let { it.encodeMs += shot.encodeMs } }
    }

    override suspend fun uiTree(format: String, includeAll: Boolean, maxNodes: Int): String {
        val e = eng()
        val m = mapper(e)
        val limit = maxNodes.coerceIn(1, 1500)
        val textOnly = format.equals("text_only", true)
        val snap = withContext(Dispatchers.Default) { e.tree.snapshot(m, includeAll, limit, textOnly) }
        return when {
            textOnly -> UiTreeFormatter.textOnly(snap.nodes, snap.truncated, m.description, limit)
            format.equals("json", true) -> UiTreeFormatter.json(snap.nodes, snap.truncated, m.description)
            else -> UiTreeFormatter.outline(snap.nodes, snap.truncated, m.description, limit)
        }
    }

    override suspend fun foregroundPackage(): String? = eng().svc.foregroundPackage()

    override suspend fun awaitUiEvent(maxMs: Long) { eng().svc.awaitEvent(maxMs) }

    override suspend fun findElements(query: String): List<UiElement> {
        val e = eng()
        val m = mapper(e)
        return withContext(Dispatchers.Default) { e.tree.find(m, query).map { it.toElement() } }
    }

    // ------------------------------------------------------------- gestures

    override suspend fun tap(x: Double, y: Double): ActionOutcome {
        val e = eng(); val m = mapper(e)
        feed?.emit("tap", x.toInt(), y.toInt())
        gest { e.gestures.tap(m.toDeviceX(x), m.toDeviceY(y)) }
        return after(e, "Tapped (${fmt(x)}, ${fmt(y)})")
    }

    override suspend fun doubleTap(x: Double, y: Double): ActionOutcome {
        val e = eng(); val m = mapper(e)
        feed?.emit("double", x.toInt(), y.toInt())
        gest { e.gestures.doubleTap(m.toDeviceX(x), m.toDeviceY(y)) }
        return after(e, "Double-tapped (${fmt(x)}, ${fmt(y)})")
    }

    override suspend fun longPress(x: Double, y: Double, durationMs: Long): ActionOutcome {
        val e = eng(); val m = mapper(e)
        feed?.emit("long", x.toInt(), y.toInt(), durMs = durationMs)
        gest { e.gestures.longPress(m.toDeviceX(x), m.toDeviceY(y), durationMs) }
        return after(e, "Long-pressed (${fmt(x)}, ${fmt(y)}) for ${durationMs}ms")
    }

    override suspend fun swipe(x1: Double, y1: Double, x2: Double, y2: Double, durationMs: Long): ActionOutcome {
        val e = eng(); val m = mapper(e)
        feed?.emit("swipe", x1.toInt(), y1.toInt(), x2.toInt(), y2.toInt(), durationMs)
        gest { e.gestures.swipe(m.toDeviceX(x1), m.toDeviceY(y1), m.toDeviceX(x2), m.toDeviceY(y2), durationMs) }
        return after(e, "Swiped (${fmt(x1)}, ${fmt(y1)}) → (${fmt(x2)}, ${fmt(y2)})")
    }

    override suspend fun scroll(direction: String, x: Double?, y: Double?, distance: Double?): ActionOutcome {
        val e = eng(); val m = mapper(e)
        val cx = x ?: (m.imageW / 2.0); val cy = y ?: (m.imageH / 2.0)
        val dir = direction.lowercase()
        // "down" reveals content further down the page: the finger moves upward.
        val (dx, dy) = when (dir) {
            "down" -> 0.0 to -1.0
            "up" -> 0.0 to 1.0
            "right" -> -1.0 to 0.0
            "left" -> 1.0 to 0.0
            else -> throw DeviceException("direction must be one of up, down, left, right")
        }
        val span = distance ?: ((if (dx != 0.0) m.imageW else m.imageH) * 0.6)
        val sx = cx - dx * span / 2; val sy = cy - dy * span / 2
        val ex = cx + dx * span / 2; val ey = cy + dy * span / 2
        feed?.emit("swipe", sx.toInt(), sy.toInt(), ex.toInt(), ey.toInt(), 350)
        gest { e.gestures.swipe(m.toDeviceX(sx), m.toDeviceY(sy), m.toDeviceX(ex), m.toDeviceY(ey), 350) }
        return after(e, "Scrolled $dir by ${span.toInt()}px")
    }

    override suspend fun drag(x1: Double, y1: Double, x2: Double, y2: Double, durationMs: Long): ActionOutcome {
        val e = eng(); val m = mapper(e)
        feed?.emit("swipe", x1.toInt(), y1.toInt(), x2.toInt(), y2.toInt(), durationMs + 400)
        gest { e.gestures.drag(m.toDeviceX(x1), m.toDeviceY(y1), m.toDeviceX(x2), m.toDeviceY(y2), durationMs) }
        return after(e, "Dragged (${fmt(x1)}, ${fmt(y1)}) → (${fmt(x2)}, ${fmt(y2)})")
    }

    override suspend fun pinch(x: Double, y: Double, zoomIn: Boolean): ActionOutcome {
        val e = eng(); val m = mapper(e)
        val unit = min(m.screenW, m.screenH).toFloat()
        gest {
            e.gestures.pinch(
                m.toDeviceX(x), m.toDeviceY(y), zoomIn,
                radiusFar = unit * 0.30f, radiusNear = unit * 0.05f, durationMs = 400,
                maxX = (m.screenW - 1).toFloat(), maxY = (m.screenH - 1).toFloat(),
            )
        }
        return after(e, "Pinched ${if (zoomIn) "in (zoom in)" else "out (zoom out)"} at (${fmt(x)}, ${fmt(y)})")
    }

    override suspend fun draw(strokes: List<List<Pt>>, durationMsPerStroke: Long): ActionOutcome {
        val e = eng(); val m = mapper(e)
        val plan = try {
            DrawPlanner.plan(
                strokes, durationMsPerStroke,
                android.accessibilityservice.GestureDescription.getMaxGestureDuration(),
                android.accessibilityservice.GestureDescription.getMaxStrokeCount(),
            )
        } catch (ex: IllegalArgumentException) { throw DeviceException(ex.message ?: "invalid strokes") }
        val first = strokes.first().first(); val last = strokes.last().last()
        feed?.emit("swipe", first.x.toInt(), first.y.toInt(), last.x.toInt(), last.y.toInt(), plan.sumOf { it.totalMs })
        val dev = plan.map { g ->
            PlannedGesture(g.strokes.map { s -> PlannedStroke(s.points.map { Pt(m.toDeviceX(it.x).toDouble(), m.toDeviceY(it.y).toDouble()) }, s.startMs, s.durationMs) })
        }
        gest { e.gestures.drawGestures(dev) }
        val points = strokes.sumOf { it.size }
        return after(e, "Drew ${strokes.size} stroke(s) / $points points in ${plan.size} gesture(s)")
    }

    // ------------------------------------------------------------- text & keys

    override suspend fun typeText(text: String, x: Double?, y: Double?, clear: Boolean, submit: Boolean): ActionOutcome {
        val e = eng(); val m = mapper(e)
        if (x != null && y != null) {
            gest { e.gestures.tap(m.toDeviceX(x), m.toDeviceY(y)) }
            e.svc.awaitSettled(150, 1000)
        }
        val typed = e.text.type(text, clear, submit)
        val b = typed.bounds
        e.gestures.typeIndicator(b.exactCenterX(), b.exactCenterY())
        val r = typed.result
        val note = r.note?.let { " WARNING: $it" } ?: ""
        return after(e, "Typed ${text.length} chars (${r.method}${if (r.verified) ", verified" else ", unverified"}${if (clear) ", replaced" else ""}${if (submit) ", submitted" else ""})$note")
    }

    override suspend fun pressKey(key: String): ActionOutcome {
        val e = eng()
        val k = key.lowercase().trim().replace(' ', '_').replace('-', '_')
        val global = when (k) {
            "home" -> AccessibilityService.GLOBAL_ACTION_HOME
            "back" -> AccessibilityService.GLOBAL_ACTION_BACK
            "recents", "recent_apps", "app_switch" -> AccessibilityService.GLOBAL_ACTION_RECENTS
            "notifications" -> AccessibilityService.GLOBAL_ACTION_NOTIFICATIONS
            "quick_settings" -> AccessibilityService.GLOBAL_ACTION_QUICK_SETTINGS
            "power_dialog", "power" -> AccessibilityService.GLOBAL_ACTION_POWER_DIALOG
            "lock_screen", "lock" -> AccessibilityService.GLOBAL_ACTION_LOCK_SCREEN
            "take_system_screenshot", "system_screenshot" -> AccessibilityService.GLOBAL_ACTION_TAKE_SCREENSHOT
            "split_screen" -> AccessibilityService.GLOBAL_ACTION_TOGGLE_SPLIT_SCREEN
            else -> null
        }
        if (global != null) {
            val ok = withContext(Dispatchers.Main) { e.svc.performGlobalAction(global) }
            if (!ok) throw DeviceException("The system refused the '$k' action")
            return after(e, "Pressed $k")
        }
        val imeKey = ImeKeys.normalize(if (k in setOf("search", "submit", "go", "done")) "enter" else k)
        if (ImeKeys.isImeKey(imeKey) && e.text.ime.hasConnection() && e.text.ime.press(imeKey)) return after(e, "Pressed $k (Hands keyboard)")
        when (k) {
            "enter", "search", "submit", "go", "done" ->
                if (!e.text.submitIme()) throw DeviceException("No focused text field accepted Enter; tap a field first")
            "backspace", "delete" ->
                if (!e.text.backspace()) throw DeviceException("No focused text field; tap one first")
            else -> throw DeviceException(
                if (ImeKeys.isImeKey(imeKey)) "Key '$key' needs the Hands keyboard: enable it in Android keyboard settings (the Hands app offers a shortcut) and focus a text field."
                else "Unknown key '$key'. Valid: home, back, recents, notifications, quick_settings, power_dialog, lock_screen, take_system_screenshot, split_screen, enter, search, backspace, and with the Hands keyboard: tab, delete, left, right, up, down, escape, select_all",
            )
        }
        return after(e, "Pressed $k")
    }

    override suspend fun setClipboard(text: String): ActionOutcome {
        val e = eng()
        e.text.setClipboard(text)
        return ActionOutcome("Clipboard set (${text.length} chars). Paste with a long-press on a text field.")
    }

    // ------------------------------------------------------------- apps

    override suspend fun openApp(name: String): ActionOutcome {
        val e = eng()
        val target = withContext(Dispatchers.Default) { apps.resolve(name) }
            ?: throw DeviceException("No installed app matches \"$name\". Call list_apps to see what is available.")
        withContext(Dispatchers.Main) { apps.launch(target) }
        // Return as soon as the target app is in the foreground instead of a fixed settle.
        val t0 = android.os.SystemClock.elapsedRealtime()
        val up = awaitCondition(4000, 40, android.os.SystemClock::elapsedRealtime, { e.svc.awaitEvent(it) }) { e.svc.foregroundPackage() == target.packageName }
        coroutineContext[CallTiming]?.let { it.settleMs += android.os.SystemClock.elapsedRealtime() - t0 }
        val ctx = coroutineContext[SettleContext]
        val label = "Launched ${target.label} (${target.packageName})" + if (up) "" else " (foreground not confirmed after 4 s)"
        if (ctx?.mode == SettleMode.None) return ActionOutcome("$label. Settle skipped (settle=none).")
        return after(e, label, 0, 500)
    }

    override suspend fun listApps(query: String?): List<AppEntry> {
        eng()
        return withContext(Dispatchers.Default) { apps.list(query) }
    }

    override suspend fun currentApp(): String {
        val e = eng()
        val pkg = e.svc.foregroundPackage() ?: return "unknown"
        val label = runCatching { app.packageManager.getApplicationLabel(app.packageManager.getApplicationInfo(pkg, 0)).toString() }.getOrNull()
        return if (label != null) "$label — $pkg" else pkg
    }

    override suspend fun waitMs(ms: Long): ActionOutcome {
        val t = ms.coerceIn(0, 10_000)
        delay(t)
        return ActionOutcome("Waited ${t}ms")
    }

    // ------------------------------------------------------------- files

    private suspend fun <T> io(block: () -> T): T = withContext(Dispatchers.IO) {
        try { block() } catch (e: PathGuard.Escape) { throw DeviceException(e.message ?: "path rejected") }
    }

    override suspend fun listFiles(path: String, recursive: Boolean, pattern: String?, limit: Int, details: Boolean) = io { files.list(path, recursive, pattern, limit, details) }
    override suspend fun fileInfo(path: String) = io { files.info(path) }
    override suspend fun moveFiles(items: List<MoveItem>) = io { files.move(items) }
    override suspend fun copyFiles(items: List<MoveItem>) = io { files.copy(items) }
    override suspend fun makeDir(path: String) = ActionOutcome(io { files.mkdir(path) })
    override suspend fun deleteFiles(paths: List<String>) = io { files.delete(paths) }

    private fun readImageMeta(f: File): ImageMeta? {
        val o = BitmapFactory.Options().apply { inJustDecodeBounds = true }
        BitmapFactory.decodeFile(f.path, o)
        if (o.outWidth <= 0) return null
        val date = if (f.extension.lowercase() in setOf("jpg", "jpeg")) runCatching {
            ExifInterface(f.path).getAttribute(ExifInterface.TAG_DATETIME_ORIGINAL)
        }.getOrNull() else null
        return ImageMeta(o.outWidth, o.outHeight, date)
    }

    // ------------------------------------------------------------- recording

    override suspend fun startRecording() = recorder.start()
    override suspend fun stopRecording() = recorder.stop()
}
