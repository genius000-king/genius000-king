package app.hands.mcp

import app.hands.device.DeviceApi
import app.hands.device.UiElement
import kotlin.math.min

/**
 * Event-driven waiting for chained steps: checks right away, then re-checks every <= 40 ms or as soon as the
 * device reports a UI event, and returns the moment the condition holds. Never a fixed sleep.
 */
class UiWait(private val device: DeviceApi) {
    suspend fun <T : Any> until(timeoutMs: Long, check: suspend () -> T?): T? {
        val end = device.nowMs() + timeoutMs
        while (true) {
            check()?.let { return it }
            val left = end - device.nowMs()
            if (left <= 0) return null
            device.awaitUiEvent(min(POLL_MS, left))
        }
    }

    companion object { const val POLL_MS = 40L }
}

/** A `wait_for` condition. At least one of text / id / desc / package is required. */
data class WaitSpec(val text: String?, val id: String?, val desc: String?, val pkg: String?, val gone: Boolean) {
    init { require(text != null || id != null || desc != null || pkg != null) { "wait_for needs at least one of text, id, desc, package" } }

    fun matches(e: UiElement): Boolean =
        (text == null || e.text.contains(text, true)) &&
            (desc == null || e.desc.contains(desc, true)) &&
            (id == null || e.id.contains(id, true))

    val hasElementPart get() = text != null || id != null || desc != null

    /** Human-readable form for results and errors. */
    fun describe(): String = listOfNotNull(text?.let { "text \"$it\"" }, desc?.let { "desc \"$it\"" }, id?.let { "id $it" }, pkg?.let { "package $it" }).joinToString(", ") +
        if (gone) " to disappear" else ""

    /** True when the condition holds NOW. */
    suspend fun holds(device: DeviceApi): Boolean {
        var present = true
        if (hasElementPart) present = device.findElements(text ?: desc ?: id!!).any { matches(it) }
        if (present && pkg != null) present = device.foregroundPackage() == pkg
        return if (gone) !present else present
    }
}

/** Per-step settle policy inside `batch` / `open_app.then`. */
object BatchPlanner {
    private val SELF_WAITING = setOf("tap_element", "type_into", "wait_for", "open_app")

    /**
     * A step followed by an element-targeted step does not settle (that step waits for its own target);
     * a step followed by a coordinate-only step (or the last step) settles briefly (quiet 80 ms, max 800 ms).
     */
    fun settleFor(steps: List<Pair<String, kotlinx.serialization.json.JsonObject>>, i: Int): app.hands.device.SettleContext {
        val next = steps.getOrNull(i + 1)?.first
        return if (next != null && next in SELF_WAITING) app.hands.device.SettleContext(app.hands.device.SettleMode.None)
        else app.hands.device.SettleContext(app.hands.device.SettleMode.Auto, app.hands.device.SettleContext.BATCH_QUIET_MS, app.hands.device.SettleContext.DEFAULT_MAX_MS)
    }
}
