package app.hands.mcp

import app.hands.device.*

/** Records calls; behaviour can be tweaked per test. */
class FakeDevice : DeviceApi {
    val calls = mutableListOf<String>()
    var elements: List<UiElement> = emptyList()
    var failTap: String? = null

    // virtual time + recorded sleeps: tests assert that chained steps never use fixed sleeps
    var now = 0L
    val sleeps = mutableListOf<Long>()
    val settles = mutableListOf<SettleContext?>()
    var fgPkg: String? = "com.fake.home"
    val appearAt = mutableMapOf<String, Long>()
    val goneAt = mutableMapOf<String, Long>()
    override fun nowMs() = now
    override suspend fun awaitUiEvent(maxMs: Long) { sleeps += maxMs; now += maxMs }
    override suspend fun foregroundPackage(): String? = fgPkg
    var typeFailsUntil = 0L
    var screenshotFails = false
    val png = byteArrayOf(1, 2, 3, 4)

    override suspend fun deviceInfo() = "Fake device\nCoordinate space: 100x200 (matches screenshot). Origin top-left."
    override suspend fun screenshot(options: ShotOptions): Screenshot {
        calls += "screenshot grid=${options.grid} fmt=${options.format} max=${options.maxSide} q=${options.quality}"
        if (screenshotFails) throw DeviceException(A11Y_OFF_MESSAGE)
        return Screenshot(png, "image/jpeg", 100, 200)
    }
    override suspend fun uiTree(format: String, includeAll: Boolean, maxNodes: Int): String { calls += "tree $format $includeAll $maxNodes"; return "tree" }
    override suspend fun findElements(query: String): List<UiElement> {
        calls += "find $query"
        return elements.filter { it.text.contains(query, true) && (appearAt[it.text] ?: 0L) <= now && (goneAt[it.text] ?: Long.MAX_VALUE) > now }
    }
    var lastSettle: SettleContext? = null
    val tapTimes = mutableListOf<Long>()
    override suspend fun draw(strokes: List<List<Pt>>, durationMsPerStroke: Long): ActionOutcome { calls += "draw ${strokes.size} ${strokes.sumOf { it.size }} $durationMsPerStroke"; lastSettle = kotlin.coroutines.coroutineContext[SettleContext]; return ActionOutcome("Drew ${strokes.size} strokes") }
    override suspend fun tap(x: Double, y: Double): ActionOutcome { calls += "tap $x,$y"; lastSettle = kotlin.coroutines.coroutineContext[SettleContext]; settles += lastSettle; tapTimes += now; failTap?.let { throw DeviceException(it) }; return ActionOutcome("Tapped") }
    override suspend fun doubleTap(x: Double, y: Double): ActionOutcome { calls += "double $x,$y"; return ActionOutcome("ok") }
    override suspend fun longPress(x: Double, y: Double, durationMs: Long): ActionOutcome { calls += "long $x,$y,$durationMs"; return ActionOutcome("ok") }
    override suspend fun swipe(x1: Double, y1: Double, x2: Double, y2: Double, durationMs: Long): ActionOutcome { calls += "swipe $x1,$y1,$x2,$y2,$durationMs"; return ActionOutcome("ok") }
    override suspend fun scroll(direction: String, x: Double?, y: Double?, distance: Double?): ActionOutcome { calls += "scroll $direction"; return ActionOutcome("ok") }
    override suspend fun drag(x1: Double, y1: Double, x2: Double, y2: Double, durationMs: Long): ActionOutcome { calls += "drag"; return ActionOutcome("ok") }
    override suspend fun pinch(x: Double, y: Double, zoomIn: Boolean): ActionOutcome { calls += "pinch zoomIn=$zoomIn"; return ActionOutcome("ok") }
    override suspend fun typeText(text: String, x: Double?, y: Double?, clear: Boolean, submit: Boolean): ActionOutcome {
        if (now < typeFailsUntil) throw DeviceException("No text field is focused; tap one first")
        calls += "type $text clear=$clear submit=$submit"; return ActionOutcome("typed")
    }
    override suspend fun pressKey(key: String): ActionOutcome { calls += "key $key"; return ActionOutcome("ok") }
    override suspend fun setClipboard(text: String): ActionOutcome { calls += "clip"; return ActionOutcome("ok") }
    override suspend fun openApp(name: String): ActionOutcome { calls += "open $name"; fgPkg = name; settles += kotlin.coroutines.coroutineContext[SettleContext]; return ActionOutcome("Launched $name") }
    override suspend fun listApps(query: String?) = listOf(AppEntry("Chrome", "com.android.chrome"))
    override suspend fun currentApp() = "Chrome — com.android.chrome"
    override suspend fun waitMs(ms: Long): ActionOutcome { calls += "wait $ms"; return ActionOutcome("Waited") }
    override suspend fun listFiles(path: String, recursive: Boolean, pattern: String?, limit: Int, details: Boolean) =
        FileListing(listOf(FileEntry("/DCIM/a.jpg", "a.jpg", false, 2048, 0, 10, 20, "2024:01:01")), false)
    override suspend fun fileInfo(path: String) = FileEntry(path, "x", false, 1, 0)
    override suspend fun moveFiles(items: List<MoveItem>): BatchResult { calls += "move ${items.size}"; return BatchResult(items.map { "ok: ${it.from}" }, items.size, 0) }
    override suspend fun copyFiles(items: List<MoveItem>) = BatchResult(emptyList(), 0, 0)
    override suspend fun makeDir(path: String) = ActionOutcome("Created $path")
    override suspend fun deleteFiles(paths: List<String>): BatchResult { calls += "delete ${paths.size}"; return BatchResult(paths.map { "ok: $it" }, paths.size, 0) }
    override suspend fun startRecording() = "started"
    override suspend fun stopRecording() = "stopped"
}
