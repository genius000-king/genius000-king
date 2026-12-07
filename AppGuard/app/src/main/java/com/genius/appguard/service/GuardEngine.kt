package com.genius.appguard.service

import android.accessibilityservice.AccessibilityService
import android.graphics.Rect
import android.os.Build
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import android.util.Log
import android.view.accessibility.AccessibilityEvent
import com.genius.appguard.domain.geometry.IntRect
import com.genius.appguard.domain.geometry.ShieldGeometry
import com.genius.appguard.domain.geometry.VisibleArea
import com.genius.appguard.domain.matching.NodeMatcher
import com.genius.appguard.domain.matching.NodeSnapshot
import com.genius.appguard.domain.model.BlockRule
import com.genius.appguard.domain.model.OverlayStyle
import com.genius.appguard.domain.repository.RuleRepository
import com.genius.appguard.service.overlay.OverlayController
import com.genius.appguard.service.overlay.ShieldSpec
import com.genius.appguard.service.picker.PickerSession
import com.genius.appguard.service.scan.ScanMode
import com.genius.appguard.service.scan.ScreenScan
import com.genius.appguard.service.scan.ScreenScanner
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlinx.coroutines.channels.Channel
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.util.UUID
import java.util.concurrent.atomic.AtomicLong

/**
 * The brain of the service.
 *
 *  events ──► conflated request ──► [scan thread] read windows + nodes, match rules, clip geometry
 *                                         │
 *                                         ▼
 *                               [main thread] move / add / remove shield windows
 *
 * Bursts of events (a chat scrolling produces dozens per second) collapse into one scan,
 * and scans never overlap. A slow heartbeat re-checks positions while shields are visible,
 * for apps that move things without reporting it.
 */
class GuardEngine(
    private val service: AccessibilityService,
    private val repository: RuleRepository,
) {
    @OptIn(ExperimentalCoroutinesApi::class)
    private val scanDispatcher = Dispatchers.Default.limitedParallelism(1)
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Main.immediate)
    private val scanner = ScreenScanner(service)
    private val requests = Channel<Unit>(Channel.CONFLATED)
    private val density = service.resources.displayMetrics.density

    private val overlays = OverlayController(service, ::onShieldTouched)

    @Volatile private var watchedPackages: Set<String> = emptySet()
    /** Packages that currently have at least one active rule (excludes the picker target). */
    @Volatile private var guardedPackages: Set<String> = emptySet()
    @Volatile private var picking = false

    private val main = Handler(Looper.getMainLooper())
    /** Incremented by every scan request; a scan remembers the number it started from. */
    private val requestSeq = AtomicLong(0)
    /** The curtain comes down once a scan that started after it went up has been rendered… */
    private var curtainUntilSeq = 0L
    /** …and not before this uptime. */
    private var curtainMinUntil = 0L
    private var curtainRaisedAt = 0L
    private val curtainTimeout = Runnable { dropCurtain() }
    private val curtainRetry = Runnable { requestScan() }

    /** Package whose leaked tap we are about to undo, and until when (uptime). */
    private var pendingUndoPkg: String? = null
    private var pendingUndoUntil = 0L

    /** Last place each shield was seen (scan thread only), to hold it through one-scan blips. */
    private data class Seen(val spec: ShieldSpec, val at: Long)
    private val lastSeen = HashMap<String, Seen>()

    fun start() {
        scope.launch {
            combine(repository.rules, repository.settings, GuardBridge.pickRequest) { rules, settings, pick ->
                val active = if (settings.protectionEnabled) rules.filter { it.enabled }.map { it.packageName }.toSet() else emptySet()
                active to (active + listOfNotNull(pick?.packageName))
            }.collect { (guarded, watched) ->
                guardedPackages = guarded
                watchedPackages = watched
                requestScan()
            }
        }
        scope.launch(scanDispatcher) {
            for (ignored in requests) {
                val seq = requestSeq.get()
                try {
                    scanAndRender(seq)
                } catch (t: Throwable) {
                    Log.e(TAG, "scan failed", t)
                }
                delay(MIN_SCAN_GAP_MS)
            }
        }
        scope.launch {
            while (isActive) {
                delay(HEARTBEAT_MS)
                if (overlays.hasShields || overlays.isCapsuleShown || foregroundGuarded) requestScan()
            }
        }
    }

    fun stop() {
        main.removeCallbacks(curtainTimeout)
        overlays.destroy()
        scope.cancel()
    }

    /** Main thread. Anything that must happen *before* the next scan is done here, synchronously. */
    fun onEvent(event: AccessibilityEvent) {
        val pkg = event.packageName?.toString()
        when (event.eventType) {
            AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED -> {
                if (pkg != null && pkg == pendingUndoPkg && SystemClock.uptimeMillis() < pendingUndoUntil) {
                    // The leaked tap has just opened something: close exactly that.
                    pendingUndoPkg = null
                    service.performGlobalAction(AccessibilityService.GLOBAL_ACTION_BACK)
                }
                // A new screen/dialog of a guarded app: block everything until shields are in place.
                if (pkg != null && pkg in guardedPackages && !picking) raiseCurtain()
                requestScan()
            }
            AccessibilityEvent.TYPE_WINDOWS_CHANGED -> requestScan()
            AccessibilityEvent.TYPE_VIEW_SCROLLED -> if (pkg in watchedPackages) {
                coverScroll(event)
                requestScan()
            }
            AccessibilityEvent.TYPE_VIEW_CLICKED,
            AccessibilityEvent.TYPE_VIEW_LONG_CLICKED -> if (pkg != null && pkg in guardedPackages && !picking) catchLeak(event, pkg)
            else -> if (pkg in watchedPackages) requestScan()
        }
    }

    fun requestScan() {
        requestSeq.incrementAndGet()
        requests.trySend(Unit)
    }

    // ------------------------------------------------------------------ fail-closed layers

    @Volatile private var foregroundGuarded = false

    private fun raiseCurtain(minMs: Long = 0) {
        val (sw, sh) = ScreenMetrics.size(service)
        val now = SystemClock.uptimeMillis()
        if (!overlays.isCurtainUp) curtainRaisedAt = now
        overlays.raiseCurtain(IntRect(0, 0, sw, sh))
        curtainUntilSeq = requestSeq.get() + 1 // the requestScan() that follows
        curtainMinUntil = maxOf(curtainMinUntil, now + minMs)
        main.removeCallbacks(curtainTimeout)
        main.postDelayed(curtainTimeout, maxOf(CURTAIN_MAX_MS, curtainMinUntil - now))
    }

    private fun dropCurtain() {
        curtainUntilSeq = 0
        curtainMinUntil = 0
        main.removeCallbacks(curtainTimeout)
        main.removeCallbacks(curtainRetry)
        overlays.lowerCurtain()
    }

    /**
     * Main thread, after a render. The curtain only comes down when the screen is understood:
     * a protected element was found, or the screen had time to settle without one.
     */
    private fun maybeDropCurtain(seq: Long, foundGuarded: Boolean) {
        if (curtainUntilSeq == 0L || seq < curtainUntilSeq) return
        val now = SystemClock.uptimeMillis()
        val settled = foundGuarded || now - curtainRaisedAt >= CURTAIN_SETTLE_MS
        if (settled && now >= curtainMinUntil) {
            dropCurtain()
        } else {
            main.removeCallbacks(curtainRetry)
            main.postDelayed(curtainRetry, maxOf(curtainMinUntil - now, 40L))
        }
    }

    private fun coverScroll(event: AccessibilityEvent) {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.P || !overlays.hasShields) return
        val dx = event.scrollDeltaX
        val dy = event.scrollDeltaY
        if (dx == 0 && dy == 0) return
        val source = try { event.source } catch (t: Throwable) { null } ?: return
        val r = Rect().also { source.getBoundsInScreen(it) }
        // Content moves opposite to the scroll position change.
        overlays.coverScroll(IntRect(r.left, r.top, r.right, r.bottom), -dx, -dy)
    }

    /** Last line of defence: a click on a protected element got through — undo it immediately. */
    private fun catchLeak(event: AccessibilityEvent, pkg: String) {
        val source = try { event.source } catch (t: Throwable) { null } ?: return
        val node = scanner.snapshotOf(source)
        val rule = repository.rules.value.firstOrNull {
            it.enabled && it.undoLeaks && it.packageName == pkg && NodeMatcher.isProtectedElement(it.signature, node, it.matchAll)
        } ?: return
        // Do not press Back now: the click opens its screen a few hundred ms later, so Back now
        // would close the *current* screen and the new one would still appear on top.
        // Instead freeze the screen and wait for whatever the tap opens, then close that.
        Log.w(TAG, "Leaked tap on ${rule.name}")
        pendingUndoPkg = pkg
        pendingUndoUntil = SystemClock.uptimeMillis() + LEAK_WATCH_MS
        raiseCurtain(minMs = LEAK_FREEZE_MS)
        onShieldTouched(rule.id, node.bounds)
        requestScan()
    }

    // ------------------------------------------------------------------ tracking

    private suspend fun scanAndRender(seq: Long) {
        val settings = repository.settings.value
        val rules = if (settings.protectionEnabled) repository.rules.value.filter { it.enabled } else emptyList()
        val pick = GuardBridge.pickRequest.value

        val targets = HashMap<String, ScanMode>()
        for ((pkg, pkgRules) in rules.groupBy { it.packageName }) {
            val ids = pkgRules.mapNotNull { it.signature.viewId?.takeIf { id -> id.isNotBlank() } }
            targets[pkg] = if (ids.size == pkgRules.size) ScanMode.ByIds(ids.toSet()) else ScanMode.FullTree
        }
        if (pick != null) targets.putIfAbsent(pick.packageName, ScanMode.ByIds(emptySet()))

        val scan = scanner.scan(targets)
        val (sw, sh) = ScreenMetrics.size(service)
        val fresh = buildShields(scan, rules, sw, sh)
        val specs = withHeld(fresh, scan.foregroundPackages, rules.mapTo(HashSet()) { it.id })
        val showCapsule = pick != null && pick.packageName in scan.foregroundPackages
        val guardedOnScreen = scan.windows.filter { it.packageName in guardedPackages }
        foregroundGuarded = guardedOnScreen.isNotEmpty()
        val spare = rules.count { r -> guardedOnScreen.any { it.packageName == r.packageName } }

        withContext(Dispatchers.Main) {
            if (picking) return@withContext
            overlays.renderShields(specs)
            overlays.prewarm(spare)
            maybeDropCurtain(seq, fresh.isNotEmpty())
            if (showCapsule && pick != null) {
                overlays.showCapsule(pick.appLabel, onSelect = ::startPicking, onCancel = GuardBridge::cancelPick)
            } else {
                overlays.hideCapsule()
            }
        }
    }

    private fun buildShields(scan: ScreenScan, rules: List<BlockRule>, sw: Int, sh: Int): List<ShieldSpec> {
        val specs = ArrayList<ShieldSpec>()
        scan.windows.forEachIndexed { windowIndex, window ->
            for (rule in rules) {
                if (rule.packageName != window.packageName) continue
                val matches = NodeMatcher.match(rule.signature, window.nodes, sw, sh, rule.matchAll)
                matches.forEachIndexed { i, node ->
                    val visual = shieldRect(node.bounds, window.bounds, window.occluders, (rule.style.paddingDp * density).toInt()) ?: return@forEachIndexed
                    // Invisible margin: apps often make small icons touchable beyond their reported bounds.
                    val touch = grow(visual, (TOUCH_MARGIN_DP * density).toInt(), window.bounds, window.occluders)
                    specs += ShieldSpec("${rule.id}#$windowIndex#$i", rule.id, touch, rule.style, visual, window.packageName)
                }
            }
        }
        return specs
    }

    private fun shieldRect(element: IntRect, windowBounds: IntRect, occluders: List<IntRect>, paddingPx: Int): IntRect? {
        val visible = VisibleArea.compute(element, windowBounds, occluders) ?: return null
        if (visible.width < MIN_SIDE_PX || visible.height < MIN_SIDE_PX) return null
        return grow(visible, paddingPx, windowBounds, occluders)
    }

    /** Grow [rect] by [px] inside the window, without creeping over the keyboard or other windows. */
    private fun grow(rect: IntRect, px: Int, windowBounds: IntRect, occluders: List<IntRect>): IntRect {
        val padded = ShieldGeometry.shieldRect(rect, px, windowBounds)
        val cleaned = VisibleArea.compute(padded, windowBounds, occluders)
        return if (cleaned != null && cleaned.contains(rect)) cleaned else rect
    }

    /**
     * Fail-closed persistence. Apps redraw a pressed button, swap nodes, or report it invisible for
     * a frame; a single scan that misses the element must not open a hole. A shield that vanished
     * from the scan stays where it was for [HOLD_MS] as long as its app is still on screen.
     * Leaving the app, or switching the rule off, removes it at once.
     */
    private fun withHeld(fresh: List<ShieldSpec>, onScreen: Set<String>, activeRuleIds: Set<String>): List<ShieldSpec> {
        val now = SystemClock.uptimeMillis()
        val freshKeys = HashSet<String>(fresh.size)
        for (spec in fresh) {
            freshKeys += spec.key
            lastSeen[spec.key] = Seen(spec, now)
        }
        val held = ArrayList<ShieldSpec>()
        val it = lastSeen.entries.iterator()
        while (it.hasNext()) {
            val (key, seen) = it.next()
            if (key in freshKeys) continue
            val keep = seen.spec.packageName in onScreen && seen.spec.ruleId in activeRuleIds && now - seen.at < HOLD_MS
            if (keep) held += seen.spec else it.remove()
        }
        return if (held.isEmpty()) fresh else fresh + held
    }

    private fun onShieldTouched(ruleId: String, rect: IntRect) {
        val rule = repository.rules.value.firstOrNull { it.id == ruleId } ?: return
        if (rule.style.showMessage && rule.style.message.isNotBlank()) overlays.showMessage(rule.style.message, rect)
        scope.launch { repository.recordBlockedAttempt(ruleId) }
    }

    // ------------------------------------------------------------------ picking

    private fun startPicking() {
        val pick = GuardBridge.pickRequest.value ?: return
        picking = true
        overlays.lowerCurtain()
        overlays.hideCapsule()
        overlays.clearShields()
        scope.launch {
            val session = withContext(scanDispatcher) {
                // Let the capsule disappear first so it is not part of what the user sees.
                delay(60)
                val scan = scanner.scan(mapOf(pick.packageName to ScanMode.FullTree))
                val (sw, sh) = ScreenMetrics.size(service)
                val nodes = scan.windows.flatMap { w ->
                    w.nodes.mapNotNull { n ->
                        VisibleArea.compute(n.bounds, w.bounds, w.occluders)?.let { visible -> n.copy(bounds = visible) }
                    }
                }
                PickerSession(pick.packageName, pick.appLabel, nodes, sw, sh)
            }
            if (session.nodes.isEmpty()) {
                picking = false
                overlays.showMessage("تعذّرت قراءة هذه الشاشة، جرّب شاشة أخرى", IntRect(0, session.screenHeight / 2, session.screenWidth, session.screenHeight / 2 + 1))
                requestScan()
                return@launch
            }
            overlays.showPicker(session, onConfirm = { node -> confirmPick(session, node) }, onCancel = ::endPicking)
        }
    }

    private fun confirmPick(session: PickerSession, node: NodeSnapshot) {
        val rule = BlockRule(
            id = UUID.randomUUID().toString(),
            packageName = session.packageName,
            appLabel = session.appLabel,
            name = node.label?.take(40) ?: "عنصر في ${session.appLabel}",
            signature = NodeMatcher.signatureOf(node, session.screenWidth, session.screenHeight),
        )
        scope.launch {
            repository.upsert(rule)
            GuardBridge.onRuleCreated(rule.id)
            endPicking()
            overlays.showMessage("تم الحظر — عدّل الشكل من AppGuard", node.bounds, success = true)
        }
    }

    private fun endPicking() {
        overlays.hidePicker()
        picking = false
        requestScan()
    }

    companion object {
        private const val TAG = "AppGuard/Engine"
        /** Breathing room between back-to-back scans; events in between collapse into one. */
        private const val MIN_SCAN_GAP_MS = 8L
        /** Re-check positions this often while a guarded app is on screen (catches silent moves). */
        private const val HEARTBEAT_MS = 250L
        /** Never leave the user locked out if a scan stalls. */
        private const val CURTAIN_MAX_MS = 600L
        /** A screen without the protected element is considered settled after this long. */
        private const val CURTAIN_SETTLE_MS = 250L
        /** After a leaked tap: freeze input this long, and undo whatever opens within the watch window. */
        private const val LEAK_FREEZE_MS = 700L
        private const val LEAK_WATCH_MS = 1500L
        /** How long a shield survives scans that do not see its element (while its app is on screen). */
        private const val HOLD_MS = 500L
        /** Invisible touch margin around every shield. */
        private const val TOUCH_MARGIN_DP = 10
        private const val MIN_SIDE_PX = 4
    }
}
