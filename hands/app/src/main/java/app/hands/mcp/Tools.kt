package app.hands.mcp

import app.hands.device.A11Y_OFF_MESSAGE
import app.hands.device.ActionOutcome
import app.hands.device.BatchResult
import app.hands.device.CallTiming
import app.hands.device.DeviceApi
import app.hands.device.DeviceException
import app.hands.device.FileEntry
import app.hands.device.SettleContext
import app.hands.device.SettleMode
import kotlinx.coroutines.withContext
import app.hands.device.MoveItem
import app.hands.device.ShotOptions
import app.hands.device.UiElement
import kotlinx.serialization.json.JsonObject
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import kotlin.coroutines.cancellation.CancellationException

class ToolDef(
    val name: String,
    val description: String,
    val schema: JsonObject,
    /** True for action tools: they accept `screenshot_after`. */
    val acceptsScreenshotAfter: Boolean,
    val handler: suspend (Args) -> ToolResult,
)

/** The tool registry (SPEC §3): names, LLM-oriented descriptions, input schemas, handlers. */
class ToolRegistry(
    private val device: DeviceApi,
    /** Minimum gap (ms) between the starts of consecutive batch steps; 0 = fastest. Read per batch. */
    private val paceMs: () -> Long = { 0L },
    private val reporter: ActivityReporter = ActivityReporter.None,
    private val arabic: () -> Boolean = { false },
) {
    private val depth = java.util.concurrent.atomic.AtomicInteger(0)
    private val waiter = UiWait(device)

    val tools: List<ToolDef> = buildTools()
    private val byName = tools.associateBy { it.name }

    fun find(name: String): ToolDef? = byName[name]

    /** Runs a tool, converting every failure into an isError result; honours `screenshot_after`. */
    suspend fun call(name: String, args: JsonObject, defaultSettle: SettleContext? = null): ToolResult {
        val def = byName[name] ?: return ToolResult.error("Unknown tool: $name")
        val a = Args(args)
        val timing = CallTiming()
        val t0 = System.nanoTime()
        reporter.busy(ActivityLabel.of(name, args, arabic()))
        depth.incrementAndGet()
        val r = try { withContext(timing) { run(def, a, defaultSettle) } } finally { if (depth.decrementAndGet() == 0) reporter.idle() }
        return withTimingLine(r, timing.format((System.nanoTime() - t0) / 1_000_000))
    }

    /** Appends the `⏱` line to the last text item (or adds one when the result has no text). */
    private fun withTimingLine(r: ToolResult, line: String): ToolResult {
        val i = r.content.indexOfLast { it is Content.Text }
        if (i < 0) return ToolResult(r.content + Content.Text(line), r.isError)
        val c = r.content.toMutableList()
        c[i] = Content.Text((c[i] as Content.Text).text + "\n" + line)
        return ToolResult(c, r.isError)
    }

    private suspend fun run(def: ToolDef, a: Args, defaultSettle: SettleContext?): ToolResult {
        return try {
            val settle = if (def.acceptsScreenshotAfter) settleOf(a) ?: defaultSettle else null
            val observe = if (def.acceptsScreenshotAfter) observeOf(a) else Observe.None
            var r = if (settle != null) withContext(settle) { def.handler(a) } else def.handler(a)
            if (observe != Observe.None && !r.isError) r = withObservation(r, observe)
            r
        } catch (e: CancellationException) {
            throw e
        } catch (e: ToolError) {
            ToolResult.error(e.message ?: "Invalid arguments")
        } catch (e: DeviceException) {
            ToolResult.error(e.message ?: "Device error")
        } catch (e: Throwable) {
            ToolResult.error("Internal error: ${e.javaClass.simpleName}: ${e.message}")
        }
    }

    /** `settle` argument of an action tool; null = not given. */
    private fun settleOf(a: Args): SettleContext? {
        val mode = try { SettleContext.parse(a.str("settle")) } catch (e: IllegalArgumentException) { throw ToolError(e.message ?: "bad settle") }
        return mode?.let { SettleContext(it) }
    }

    private enum class Observe(val ui: Boolean, val shot: Boolean) { None(false, false), Screenshot(false, true), Ui(true, false), Both(true, true) }

    /** `observe_after`, with `screenshot_after=true` as an alias for observe_after=screenshot. */
    private fun observeOf(a: Args): Observe = when (val v = a.str("observe_after")?.trim()?.lowercase()) {
        null, "" -> if (a.bool("screenshot_after")) Observe.Screenshot else Observe.None
        "none" -> Observe.None
        "screenshot" -> Observe.Screenshot
        "ui" -> Observe.Ui
        "both" -> Observe.Both
        else -> throw ToolError("observe_after must be none, screenshot, ui or both (got '$v')")
    }

    /**
     * Post-action state in the same response. `ui` = cheap text_only tree (no screenshot rate limit).
     * The screenshot keeps the CURRENT coordinate space (so coordinates stay valid) with JPEG quality 70.
     */
    private suspend fun withObservation(r: ToolResult, o: Observe): ToolResult {
        val extra = ArrayList<Content>()
        if (o.ui) try {
            extra += Content.Text("UI after:\n" + device.uiTree("text_only", false, OBSERVE_UI_NODES))
        } catch (e: CancellationException) { throw e } catch (e: Throwable) {
            extra += Content.Text("(observe_after ui failed: ${e.message ?: e.javaClass.simpleName})")
        }
        if (o.shot) try {
            val s = device.screenshot(ShotOptions(quality = OBSERVE_QUALITY))
            extra += Content.Text(s.description); extra += Content.Image(s.bytes, s.mimeType)
        } catch (e: CancellationException) { throw e } catch (e: Throwable) {
            extra += Content.Text("(observe_after screenshot failed: ${e.message ?: e.javaClass.simpleName})")
        }
        return ToolResult(r.content + extra)
    }

    // ---------------------------------------------------------------- definitions

    private fun buildTools(): List<ToolDef> {
        val after = bool("screenshot_after", "Alias for observe_after=screenshot.")
        val observeProp = str("observe_after", "Return the post-action state in the same response: none (default) | ui (cheap text-only list of visible texts with centers, instant, no screenshot rate limit) | screenshot (JPEG q70) | both. Saves a round trip.", listOf("none", "screenshot", "ui", "both"))
        val settleProp = str("settle", "auto (default): wait until the UI stops changing (quiet 120 ms, max 1 s) before returning. none: return right after the gesture completes (fastest; use when chaining steps and you will verify later).", listOf("auto", "none"))
        val out = ArrayList<ToolDef>()

        fun obs(name: String, desc: String, required: List<String> = emptyList(), vararg props: Prop, h: suspend (Args) -> ToolResult) {
            out += ToolDef(name, desc, inputSchema(required, *props), false, h)
        }
        fun act(name: String, desc: String, required: List<String> = emptyList(), vararg props: Prop, h: suspend (Args) -> ToolResult) {
            out += ToolDef(name, desc, inputSchema(required, *props, after, observeProp, settleProp), true, h)
        }
        fun ok(o: ActionOutcome) = ToolResult.text(o.message)

        obs("device_info", "Describe the phone: model, Android version, real screen size, current rotation, battery, foreground app, and the exact coordinate space used by every tool (image space of the screenshot). Call once at the start.") {
            ToolResult.text(device.deviceInfo())
        }

        obs(
            "screenshot",
            "Capture the current screen as an image. ALL coordinates you pass to other tools are in this image's pixel space (origin top-left); the result text states the size. Use grid=true to overlay a labeled coordinate grid (every 100px) when you need to aim precisely. Black image usually means the app blocks screenshots (secure window). Rate-limited by Android to about 1 per second; Hands waits automatically. max_side changes the image size (and therefore the coordinate space) for this and later calls.",
            emptyList(),
            bool("grid", "Draw a labeled coordinate grid every 100 image-pixels."),
            str("format", "jpeg (default, smaller) or png (lossless).", listOf("jpeg", "png")),
            int("max_side", "Longest side of the image in pixels (320-4000). Default is the user's setting, normally 1600. Sticky: later screenshots reuse it. Presets: 800 = fast/cheap overview, 1200 = balanced, 1600 = detailed text, 2400 = fine print.", 320, 4000),
            int("quality", "JPEG quality 1-100 (default 80). Lower = smaller and faster over the tunnel (50-60 is fine for layout); ignored for png.", 1, 100),
        ) { a ->
            val s = device.screenshot(ShotOptions(a.bool("grid"), a.str("format") ?: "jpeg", a.num("max_side")?.toInt(), a.int("quality", 80).coerceIn(1, 100)))
            ToolResult(listOf(Content.Text(s.description), Content.Image(s.bytes, s.mimeType)))
        }

        obs(
            "get_ui_tree",
            "Read the on-screen accessibility tree across ALL visible windows (app, system UI, keyboard). Gives exact text, content descriptions, view ids, bounds and centers in screenshot coordinates, plus flags (click,long,edit,scroll,check,checked,focus,sel,disabled). Prefer the center `c` of an element over guessing from pixels. Default `outline` is compact text; `json` is structured; `text_only` returns just the visible texts with their centers (cheapest way to READ a page, list or product grid, including WebView content). Capped at max_nodes (default 400, max 1500). Password fields are masked. Some apps (games, canvases) expose little or nothing: use screenshot then.",
            emptyList(),
            str("format", "outline (default), json, or text_only (visible texts + centers only).", listOf("outline", "json", "text_only")),
            bool("include_all", "Include every visible node, not only labeled/interactive ones."),
            int("max_nodes", "Maximum nodes/lines to return (default 400, max 1500).", 1, 1500),
        ) { a -> ToolResult.text(device.uiTree(a.str("format") ?: "outline", a.bool("include_all"), a.int("max_nodes", 400).coerceIn(1, 1500))) }

        obs(
            "find_elements",
            "Find on-screen elements whose text, content description or view id contains `query` (case-insensitive). Returns up to 50 matches with index, class, centers and bounds in screenshot coordinates. Use the index with tap_element.",
            listOf("query"), str("query", "Substring to look for."),
        ) { a ->
            val r = device.findElements(a.reqStr("query"))
            ToolResult.text(if (r.isEmpty()) "No visible element matches \"${a.reqStr("query")}\". Try get_ui_tree or a screenshot." else r.joinToString("\n") { describe(it) })
        }

        val xy = arrayOf(num("x", "X in screenshot pixels."), num("y", "Y in screenshot pixels."))

        act("tap", "Tap (touch briefly) at a point. A visible marker appears on the phone for the user. Coordinates are screenshot pixels.", listOf("x", "y"), *xy) { a ->
            ok(device.tap(a.reqNum("x"), a.reqNum("y")))
        }
        act(
            "tap_element",
            "Find an element by text/description/id (like find_elements) and tap its center with a real touch. WAITS for the element to exist and be visible (up to timeout_ms, default 3000) and taps the instant it appears, so it is safe right after a previous step (no sleep or screenshot needed). Fails with a helpful message if it never appears. Use `index` to pick among several matches (default 0, the first in screen order).",
            listOf("query"), str("query", "Substring of text, content description or view id."), int("index", "Which match to tap (0-based). Default 0.", 0),
            int("timeout_ms", "How long to wait for the element (0-30000). Default 3000.", 0, 30000),
        ) { a ->
            val q = a.reqStr("query")
            val i = a.int("index", 0)
            val timeout = a.long("timeout_ms", DEFAULT_WAIT_MS).coerceIn(0, 30_000)
            val list = waiter.until(timeout) { device.findElements(q).takeIf { it.size > i } }
            if (list == null) {
                val seen = device.findElements(q)
                return@act ToolResult.error(
                    if (seen.isEmpty()) "No visible element matches \"$q\" (waited ${timeout} ms). Call get_ui_tree or screenshot to look again."
                    else "Only ${seen.size} element(s) match \"$q\"; index $i is out of range.",
                )
            }
            val el = list[i]
            val r = device.tap(el.cx.toDouble(), el.cy.toDouble())
            ToolResult.text("Tapped element ${describe(el)}\n${r.message}")
        }
        act(
            "wait_for",
            "Wait until something is true on screen and return THE MOMENT it is (polls the accessibility tree every 40 ms and on every UI event; no fixed sleep). Give text / id / desc (substring, case-insensitive) and/or package (app in the foreground). gone=true waits for it to disappear instead (e.g. a spinner). Errors after timeout_ms (default 3000). Use it as the last step of a batch to confirm a result.",
            emptyList(),
            str("text", "Visible text to wait for."), str("id", "View id (resource name) to wait for."), str("desc", "Content description to wait for."),
            str("package", "Package that must own the foreground, e.g. com.google.android.calculator."),
            bool("gone", "Wait for the condition to become false (element disappears / app leaves)."),
            int("timeout_ms", "Maximum wait (0-60000). Default 3000.", 0, 60000),
        ) { a ->
            val spec = try { WaitSpec(a.str("text"), a.str("id"), a.str("desc"), a.str("package"), a.bool("gone")) } catch (e: IllegalArgumentException) { throw ToolError(e.message ?: "bad condition") }
            val timeout = a.long("timeout_ms", DEFAULT_WAIT_MS).coerceIn(0, 60_000)
            val t0 = device.nowMs()
            val ok = waiter.until(timeout) { if (spec.holds(device)) true else null }
            val took = device.nowMs() - t0
            if (ok == null) ToolResult.error("Timed out after $timeout ms waiting for ${spec.describe()}. Take a screenshot or get_ui_tree to see the current state.")
            else ToolResult.text("Condition met after $took ms: ${spec.describe()}")
        }
        act(
            "type_into",
            "Wait for a text field matching `query` (text/hint/description/id; prefers editable matches), tap it to focus, and type `text` into it, all in one step. Same typing engine as type_text (instant via the Hands keyboard when enabled). submit=true presses Enter/Search afterwards; clear=true replaces existing text.",
            listOf("query", "text"),
            str("query", "Substring identifying the field (its text, hint, description or id)."), str("text", "Text to enter."),
            int("index", "Which match to use (0-based). Default: first editable match.", 0),
            bool("clear", "Replace existing text instead of appending."), bool("submit", "Press Enter/Search after typing."),
            int("timeout_ms", "How long to wait for the field and for focus (0-30000). Default 3000.", 0, 30000),
        ) { a ->
            val q = a.reqStr("query")
            val text = a.reqStr("text")
            val timeout = a.long("timeout_ms", DEFAULT_WAIT_MS).coerceIn(0, 30_000)
            val idx = a.o["index"]?.let { a.int("index", 0) }
            val field = waiter.until(timeout) {
                val l = device.findElements(q)
                if (idx != null) l.getOrNull(idx) else l.firstOrNull { "edit" in it.flags.split(',') } ?: l.firstOrNull()
            } ?: return@act ToolResult.error("No visible field matches \"$q\" (waited $timeout ms). Call get_ui_tree or screenshot to look again.")
            withContext(SettleContext(SettleMode.None)) { device.tap(field.cx.toDouble(), field.cy.toDouble()) }
            var last: DeviceException? = null
            val typed = waiter.until(timeout) {
                try { device.typeText(text, null, null, a.bool("clear"), a.bool("submit")) } catch (e: DeviceException) {
                    if (e.message?.contains("No text field is focused") == true) { last = e; null } else throw e
                }
            } ?: throw (last ?: DeviceException("The field did not take focus"))
            ToolResult.text("Typed into ${describe(field)}\n${typed.message}")
        }
        act("double_tap", "Double-tap at a point (two quick touches, e.g. to zoom or like a photo).", listOf("x", "y"), *xy) { a ->
            ok(device.doubleTap(a.reqNum("x"), a.reqNum("y")))
        }
        act(
            "long_press", "Press and hold at a point (context menus, selection, drag handles). Default 700 ms.", listOf("x", "y"), *xy,
            int("duration_ms", "Hold time in ms (100-10000). Default 700.", 100, 10000),
        ) { a -> ok(device.longPress(a.reqNum("x"), a.reqNum("y"), a.long("duration_ms", 700))) }
        act(
            "swipe", "Swipe a straight line from (x1,y1) to (x2,y2). Moves the finger; to scroll a list use `scroll`. Default 300 ms.",
            listOf("x1", "y1", "x2", "y2"),
            num("x1", "Start X."), num("y1", "Start Y."), num("x2", "End X."), num("y2", "End Y."),
            int("duration_ms", "Duration in ms (50-10000). Default 300. Longer = slower, no fling.", 50, 10000),
        ) { a -> ok(device.swipe(a.reqNum("x1"), a.reqNum("y1"), a.reqNum("x2"), a.reqNum("y2"), a.long("duration_ms", 300))) }
        act(
            "scroll",
            "Scroll the content in a direction by swiping about 60% of the screen around the center (or around x,y). direction=down reveals content further DOWN the page (finger moves up); up reveals content above; left/right likewise for horizontal lists.",
            listOf("direction"),
            str("direction", "up | down | left | right", listOf("up", "down", "left", "right")),
            num("x", "Optional center X (to scroll a specific inner list)."), num("y", "Optional center Y."),
            num("distance", "Optional swipe length in screenshot pixels."),
        ) { a -> ok(device.scroll(a.reqStr("direction"), a.num("x"), a.num("y"), a.num("distance"))) }
        act(
            "drag",
            "Press and hold at the start for 400 ms, then drag to the end (drag & drop, re-order home-screen icons, move sliders). Default movement 600 ms.",
            listOf("x1", "y1", "x2", "y2"),
            num("x1", "Start X."), num("y1", "Start Y."), num("x2", "End X."), num("y2", "End Y."),
            int("duration_ms", "Movement duration in ms (100-10000). Default 600.", 100, 10000),
        ) { a -> ok(device.drag(a.reqNum("x1"), a.reqNum("y1"), a.reqNum("x2"), a.reqNum("y2"), a.long("duration_ms", 600))) }
        act(
            "pinch", "Two-finger pinch around (x,y): direction=out spreads fingers (zoom in on maps/photos), direction=in brings them together (zoom out).",
            listOf("x", "y", "direction"), *xy, str("direction", "in | out", listOf("in", "out")),
        ) { a ->
            val d = a.reqStr("direction").lowercase()
            if (d != "in" && d != "out") throw ToolError("direction must be 'in' or 'out'")
            // "out" = fingers move apart = zoom in on the content
            ok(device.pinch(a.reqNum("x"), a.reqNum("y"), zoomIn = d == "out"))
        }
        act(
            "draw",
            "Draw many polylines in ONE call (drawings, signatures, gestures such as zig-zags). `strokes` is an array of strokes; each stroke is an array of [x,y] points in screenshot pixels, traced as ONE continuous finger stroke through all its points (use many points for curves). Strokes run one after another with a short finger lift between them, with no settle wait in between (one settle at the end). Max 200 strokes and 2000 points per call. Far faster than many `swipe` calls.",
            listOf("strokes"),
            strokesArray("strokes", "Array of strokes; each stroke = array of [x,y] points, e.g. [[[100,500],[200,450],[300,500]],[[100,700],[300,700]]]."),
            int("duration_ms_per_stroke", "Time to trace each stroke in ms (default 120, min 10). Long strokes are split automatically at the system's maximum gesture length.", 10, 60000),
        ) { a ->
            val strokes = DrawArgs.strokes(a.o["strokes"])
            ok(device.draw(strokes, a.long("duration_ms_per_stroke", 120).coerceIn(10, 60000)))
        }
        act(
            "path",
            "Trace ONE continuous finger stroke through a list of [x,y] points (a polyline / smooth curve with many points), e.g. to draw a shape or follow a slider track. Same as `draw` with a single stroke.",
            listOf("points"),
            pointsArray("points", "Points [[x,y],...] in screenshot pixels (2 or more, up to 2000)."),
            int("duration_ms", "Total tracing time in ms (default 400).", 10, 60000),
        ) { a ->
            val pts = DrawArgs.stroke(a.o["points"], "points")
            DrawArgs.check(listOf(pts))
            ok(device.draw(listOf(pts), a.long("duration_ms", 400).coerceIn(10, 60000)))
        }
        act(
            "batch",
            "Run up to 50 action steps in ONE call (big latency win over the tunnel: e.g. 9 calculator taps = 1 round trip). `actions` = [{\"tool\":\"tap\",\"args\":{\"x\":100,\"y\":200}}, ...]. Allowed tools: ${BATCH_TOOLS.joinToString(", ")}. Steps run in order back to back like a human: a step followed by tap_element / type_into / wait_for does not settle (those wait for their own target); before coordinate-only steps it settles briefly (80 ms). Override per step with args.settle. When the owner enables Visible pace, steps start at least 250 ms apart so the owner can watch. Prefer tap_element / type_into / wait_for over coordinates: they wait for the target themselves, so no screenshot or sleep is needed between steps. Returns one line per step. stop_on_error (default true) stops at the first failing step. observe_after (ui | screenshot | both) returns the final state ONCE at the very end (per-step observe_after is ignored). Use it for known sequences; use single calls when each step depends on what you see.",
            listOf("actions"),
            actionsArray("actions", "Steps: [{tool, args}]. Max 50."),
            bool("stop_on_error", "Stop at the first failed step (default true)."),
        ) { a -> runBatch(a) }
        act(
            "type_text",
            "Type text into the focused text field (appends unless clear=true). If x,y are given, taps there first to focus the field. Falls back to clipboard paste when direct input is refused. submit=true presses the keyboard Enter/Search action afterwards. Fails with 'No text field is focused' if nothing is focused: tap a field first.",
            listOf("text"), str("text", "Text to enter."), num("x", "Optional field X to tap first."), num("y", "Optional field Y to tap first."),
            bool("clear", "Replace existing text instead of appending."), bool("submit", "Press Enter/Search after typing."),
        ) { a -> ok(device.typeText(a.reqStr("text"), a.num("x"), a.num("y"), a.bool("clear"), a.bool("submit"))) }
        act(
            "press_key",
            "Press a system key or global action: home, back, recents, notifications (pull down shade), quick_settings, power_dialog, lock_screen, take_system_screenshot, split_screen, enter (IME action on focused field), search (same as enter), backspace (delete last character in focused field).",
            listOf("key"), str("key", "One of the key names above."),
        ) { a -> ok(device.pressKey(a.reqStr("key"))) }
        act(
            "open_app", "Launch an app by package name or by (fuzzy, case/diacritic-insensitive) label, e.g. \"chrome\", \"واتساب\", \"com.android.settings\". Returns as soon as the app is in the foreground. Optional `then` = batch steps to run right after launch (\"open the app and tap X\" in one call).",
            listOf("name"), str("name", "App label or package name."),
            actionsArray("then", "Optional steps [{tool,args}] to run after launch, same format as batch.actions."),
        ) { a -> openAppThen(a) }
        obs("list_apps", "List launchable apps as `label — package`, optionally filtered by `query`.", emptyList(), str("query", "Optional filter on label or package.")) { a ->
            val l = device.listApps(a.str("query"))
            ToolResult.text(if (l.isEmpty()) "No launchable apps match." else l.joinToString("\n") { "${it.label} — ${it.packageName}" })
        }
        obs("current_app", "Name and package of the app currently in the foreground.") { ToolResult.text(device.currentApp()) }
        act("wait", "Pause for `ms` milliseconds (max 10000), e.g. for an animation or page load, then optionally screenshot.", listOf("ms"), int("ms", "Milliseconds to wait (0-10000).", 0, 10000)) { a ->
            val ms = a.reqNum("ms")
            if (ms > 10_000) throw ToolError("ms must be <= 10000")
            ok(device.waitMs(ms.toLong()))
        }

        // ---- files
        obs(
            "list_files",
            "List files/folders under shared storage (root = /storage/emulated/0; also accepts /sdcard/...). Shows type, size and modified time (fast); details=true also reads image size + EXIF date (slow on big folders). Needs the user's optional 'All files access' permission.",
            listOf("path"), str("path", "Folder, e.g. /DCIM/Camera or /Download."),
            bool("recursive", "Include sub-folders."), str("pattern", "Glob like *.jpg, or plain text (contains)."),
            int("limit", "Max entries, default 300, max 10000.", 1, 10000),
            bool("details", "Include image size + EXIF date (slow on big folders)."),
        ) { a ->
            val l = device.listFiles(a.reqStr("path"), a.bool("recursive"), a.str("pattern"), a.int("limit", 300).coerceIn(1, 10000), a.bool("details"))
            ToolResult.text(if (l.entries.isEmpty()) "(empty)" else l.entries.joinToString("\n") { fileLine(it) } + if (l.truncated) "\n… truncated; narrow the path/pattern or raise limit." else "")
        }
        obs("file_info", "Details of one file or folder (size, modified time, image dimensions, EXIF date).", listOf("path"), str("path", "File or folder path.")) { a ->
            ToolResult.text(fileLine(device.fileInfo(a.reqStr("path"))))
        }
        obs(
            "move_files", "Move or rename files/folders. Each item {from,to}; if `to` is an existing folder the item is moved into it. Never overwrites. The gallery is refreshed afterwards.",
            listOf("items"), pairArray("items", "Array of {from,to}."),
        ) { a -> batch(device.moveFiles(a.objList("items").map { moveItem(it) })) }
        obs(
            "copy_files", "Copy files/folders. Each item {from,to}; if `to` is an existing folder the copy goes inside it. Never overwrites.",
            listOf("items"), pairArray("items", "Array of {from,to}."),
        ) { a -> batch(device.copyFiles(a.objList("items").map { moveItem(it) })) }
        obs("make_dir", "Create a folder (and parents).", listOf("path"), str("path", "Folder path to create.")) { a -> ok(device.makeDir(a.reqStr("path"))) }
        obs(
            "delete_files", "Delete files/folders SAFELY: they are moved to /storage/emulated/0/.hands-trash/<timestamp>/ with their original layout, so the user can restore them. Not a hard delete.",
            listOf("paths"), strArray("paths", "Paths to delete."),
        ) { a -> batch(device.deleteFiles(a.strList("paths"))) }

        obs("set_clipboard", "Put text on the phone clipboard (then long-press a field and tap Paste, or use type_text).", listOf("text"), str("text", "Text for the clipboard.")) { a ->
            ok(device.setClipboard(a.reqStr("text")))
        }
        obs(
            "start_recording",
            "Start recording the screen to Movies/Hands/*.mp4 (touch markers are recorded too). Android requires the USER to accept a system dialog once per recording: this tool opens it; you can tap 'Start now' yourself (find it with screenshot/tap_element). Returns when recording started or the user declined.",
        ) { ToolResult.text(device.startRecording()) }
        obs("stop_recording", "Stop the screen recording and return the saved file location.") { ToolResult.text(device.stopRecording()) }
        return out
    }

    private fun parseSteps(steps: List<JsonObject>): List<Pair<String, JsonObject>> {
        if (steps.isEmpty()) throw ToolError("actions must contain at least one step")
        if (steps.size > MAX_BATCH) throw ToolError("Too many steps (${steps.size}); the limit is $MAX_BATCH per batch")
        return steps.mapIndexed { i, st ->
            val name = (st["tool"] as? kotlinx.serialization.json.JsonPrimitive)?.content ?: throw ToolError("Step ${i + 1}: missing 'tool'")
            if (name !in BATCH_TOOLS) throw ToolError("Step ${i + 1}: tool '$name' is not allowed in batch. Allowed: ${BATCH_TOOLS.joinToString(", ")}")
            val args = (st["args"] as? JsonObject) ?: JsonObject(emptyMap())
            // one observation at the end only
            name to JsonObject(args.filterKeys { it != "screenshot_after" && it != "observe_after" })
        }
    }

    /** Runs validated steps; returns (lines, ok, failed). Each step line is `N. tool OK|FAILED: first line`. */
    private suspend fun runSteps(parsed: List<Pair<String, JsonObject>>, stopOnError: Boolean): Triple<List<String>, Int, Int> {
        val lines = ArrayList<String>()
        var ok = 0; var failed = 0
        val gate = PaceGate(paceMs, device::nowMs)
        for ((i, step) in parsed.withIndex()) {
            val (name, args) = step
            gate.beforeStep()
            val r = call(name, args, BatchPlanner.settleFor(parsed, i))
            val msg = (r.firstText ?: "").lineSequence().firstOrNull().orEmpty().take(160)
            if (r.isError) {
                failed++; lines += "${i + 1}. $name FAILED: $msg"
                if (stopOnError) { lines += "Stopped after step ${i + 1} (stop_on_error); ${parsed.size - i - 1} step(s) not run."; break }
            } else { ok++; lines += "${i + 1}. $name OK: $msg" }
        }
        return Triple(lines, ok, failed)
    }

    private suspend fun runBatch(a: Args): ToolResult {
        val parsed = parseSteps(a.objList("actions"))
        val stopOnError = a.bool("stop_on_error", true)
        val (lines, ok, failed) = runSteps(parsed, stopOnError)
        val text = (lines + "$ok ok, $failed failed.").joinToString("\n")
        return if (failed > 0 && (stopOnError || ok == 0)) ToolResult.error(text) else ToolResult.text(text)
    }

    private suspend fun openAppThen(a: Args): ToolResult {
        val then = a.o["then"]
        val parsed = if (then == null) null else parseSteps(a.objList("then")) // validate BEFORE launching
        val launched = device.openApp(a.reqStr("name"))
        if (parsed == null) return ToolResult.text(launched.message)
        val (lines, ok, failed) = runSteps(parsed, a.bool("stop_on_error", true))
        val text = (listOf(launched.message) + lines + "$ok ok, $failed failed.").joinToString("\n")
        return if (failed > 0) ToolResult.error(text) else ToolResult.text(text)
    }

    private fun moveItem(o: JsonObject): MoveItem {
        val a = Args(o)
        return MoveItem(a.reqStr("from"), a.reqStr("to"))
    }

    private fun batch(r: BatchResult): ToolResult {
        val text = r.lines.joinToString("\n") + "\n${r.okCount} ok, ${r.errorCount} failed."
        return if (r.okCount == 0 && r.errorCount > 0) ToolResult.error(text) else ToolResult.text(text)
    }

    private fun describe(e: UiElement): String = buildString {
        append('[').append(e.index).append("] ").append(e.cls)
        if (e.text.isNotEmpty()) append(" \"").append(e.text.take(120)).append('"')
        if (e.desc.isNotEmpty() && e.desc != e.text) append(" desc=\"").append(e.desc.take(120)).append('"')
        if (e.id.isNotEmpty()) append(" id=").append(e.id)
        append(" c=").append(e.cx).append(',').append(e.cy)
        append(" b=").append(e.bounds.joinToString(","))
        if (e.flags.isNotEmpty()) append(' ').append(e.flags)
    }

    private fun fileLine(f: FileEntry): String {
        val t = SimpleDateFormat("yyyy-MM-dd'T'HH:mm", Locale.US).format(Date(f.modifiedMs))
        val sb = StringBuilder(if (f.isDir) "D " else "F ").append(f.path)
        if (!f.isDir) sb.append("  ").append(human(f.size))
        sb.append("  ").append(t)
        if (f.imageWidth != null) sb.append("  ").append(f.imageWidth).append('x').append(f.imageHeight)
        if (f.exifDate != null) sb.append("  exif=").append(f.exifDate)
        return sb.toString()
    }

    private fun human(b: Long): String = when {
        b >= 1L shl 30 -> String.format(Locale.US, "%.1fGB", b / 1073741824.0)
        b >= 1L shl 20 -> String.format(Locale.US, "%.1fMB", b / 1048576.0)
        b >= 1L shl 10 -> String.format(Locale.US, "%.1fKB", b / 1024.0)
        else -> "${b}B"
    }

    companion object {
        const val OFF_MESSAGE = A11Y_OFF_MESSAGE
        const val MAX_BATCH = 50
        private const val DEFAULT_WAIT_MS = 3000L
        private const val OBSERVE_QUALITY = 70
        private const val OBSERVE_UI_NODES = 200
        val BATCH_TOOLS = listOf("tap", "tap_element", "double_tap", "long_press", "swipe", "drag", "scroll", "pinch", "type_text", "press_key", "wait", "open_app", "draw", "path", "wait_for", "type_into")
    }
}
