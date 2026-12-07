package app.hands.device

/** Thrown for any failure that should reach the model as an MCP tool error (isError=true). */
class DeviceException(message: String, cause: Throwable? = null) : Exception(message, cause)

const val A11Y_OFF_MESSAGE =
    "Accessibility service is off. Ask the user to enable Hands in Settings → Accessibility."

data class ShotOptions(val grid: Boolean = false, val format: String = "jpeg", val maxSide: Int? = null, val quality: Int = 80)

class Screenshot(
    val bytes: ByteArray,
    val mimeType: String,
    val width: Int,
    val height: Int,
    /** Extra warning text, e.g. "screen looks black: secure window". */
    val note: String? = null,
    val encodeMs: Long = 0,
) {
    val description: String
        get() = "Coordinate space: ${width}x${height} (matches screenshot). Origin top-left." + (note?.let { " $it" } ?: "")
}

/** Result text of an action, already including the settle info. */
data class ActionOutcome(val message: String)

data class UiElement(
    val index: Int,
    val cls: String,
    val text: String,
    val desc: String,
    val id: String,
    /** [left, top, right, bottom] in image space. */
    val bounds: IntArray,
    val cx: Int,
    val cy: Int,
    val flags: String,
)

data class AppEntry(val label: String, val packageName: String)

data class FileEntry(
    val path: String,
    val name: String,
    val isDir: Boolean,
    val size: Long,
    val modifiedMs: Long,
    val imageWidth: Int? = null,
    val imageHeight: Int? = null,
    val exifDate: String? = null,
)

data class FileListing(val entries: List<FileEntry>, val truncated: Boolean)

data class MoveItem(val from: String, val to: String)

/** One line per item, success or error; never throws for a single item failing. */
data class BatchResult(val lines: List<String>, val okCount: Int, val errorCount: Int)

/**
 * Everything the MCP layer needs from the phone. Implemented by [AndroidDevice] on a real device
 * and by a fake in unit tests. Coordinates are always in screenshot image space.
 */
interface DeviceApi {
    suspend fun deviceInfo(): String
    suspend fun screenshot(options: ShotOptions = ShotOptions()): Screenshot
    suspend fun uiTree(format: String = "outline", includeAll: Boolean = false, maxNodes: Int = 400): String
    suspend fun findElements(query: String): List<UiElement>

    /** Package that owns the screen (focused application window), or null if unknown. */
    suspend fun foregroundPackage(): String?

    /** Monotonic clock in ms; overridable so chained-step logic is testable with virtual time. */
    fun nowMs(): Long = System.nanoTime() / 1_000_000

    /** Suspends until the next UI event or [maxMs] passes (pollers wake the moment something changes). */
    suspend fun awaitUiEvent(maxMs: Long) { kotlinx.coroutines.delay(maxMs) }

    suspend fun tap(x: Double, y: Double): ActionOutcome
    suspend fun doubleTap(x: Double, y: Double): ActionOutcome
    suspend fun longPress(x: Double, y: Double, durationMs: Long = 700): ActionOutcome
    suspend fun swipe(x1: Double, y1: Double, x2: Double, y2: Double, durationMs: Long = 300): ActionOutcome
    suspend fun scroll(direction: String, x: Double? = null, y: Double? = null, distance: Double? = null): ActionOutcome
    suspend fun drag(x1: Double, y1: Double, x2: Double, y2: Double, durationMs: Long = 600): ActionOutcome
    suspend fun pinch(x: Double, y: Double, zoomIn: Boolean): ActionOutcome

    /** Many polylines in one call: each stroke is one continuous finger stroke; settles once at the end. */
    suspend fun draw(strokes: List<List<Pt>>, durationMsPerStroke: Long = 120): ActionOutcome

    suspend fun typeText(text: String, x: Double? = null, y: Double? = null, clear: Boolean = false, submit: Boolean = false): ActionOutcome
    suspend fun pressKey(key: String): ActionOutcome
    suspend fun setClipboard(text: String): ActionOutcome

    suspend fun openApp(name: String): ActionOutcome
    suspend fun listApps(query: String? = null): List<AppEntry>
    suspend fun currentApp(): String
    suspend fun waitMs(ms: Long): ActionOutcome

    suspend fun listFiles(path: String, recursive: Boolean = false, pattern: String? = null, limit: Int = 300, details: Boolean = false): FileListing
    suspend fun fileInfo(path: String): FileEntry
    suspend fun moveFiles(items: List<MoveItem>): BatchResult
    suspend fun copyFiles(items: List<MoveItem>): BatchResult
    suspend fun makeDir(path: String): ActionOutcome
    suspend fun deleteFiles(paths: List<String>): BatchResult

    suspend fun startRecording(): String
    suspend fun stopRecording(): String
}

/** User-tunable bits the engine needs. Backed by DataStore in the app, fixed values in tests. */
interface DeviceConfig {
    val maxSide: Int
    val touchIndicators: Boolean
    /** Stay on the Hands keyboard after typing instead of switching back to the previous one. */
    val keepHandsKeyboard: Boolean get() = false
}

/** Lets the engine ask for a screen recording without knowing about Activities / MediaProjection. */
interface RecorderApi {
    suspend fun start(): String
    suspend fun stop(): String
}
