package app.hands.mcp

import kotlinx.coroutines.delay
import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive

/** "Human pace": enforces a minimum gap between the START of consecutive steps; a slow step adds no extra delay. */
class PaceGate(private val gapMs: () -> Long, private val clock: () -> Long, private val sleep: suspend (Long) -> Unit = { delay(it) }) {
    private var lastStart = -1L

    /** Call right before each step: waits the remaining part of the gap (if any), then records the step start. */
    suspend fun beforeStep() {
        val gap = gapMs()
        if (gap > 0 && lastStart >= 0) {
            val wait = gap - (clock() - lastStart)
            if (wait > 0) sleep(wait)
        }
        lastStart = clock()
    }

    companion object { const val DEFAULT_GAP_MS = 250L }
}

/** What the owner sees on the phone while the AI works. The mcp layer only knows this interface. */
interface ActivityReporter {
    /** A tool call (or batch step) is starting; [label] is a short human description. */
    fun busy(label: String)
    /** A call returned: the AI is deciding its next step. */
    fun idle()
    /** Server stopped or control paused: hide immediately. */
    fun off()

    object None : ActivityReporter {
        override fun busy(label: String) {}
        override fun idle() {}
        override fun off() {}
    }
}

/** Pure mapper from a tool call to the short status text (Arabic or English). */
object ActivityLabel {
    fun thinking(ar: Boolean) = if (ar) "يفكّر…" else "Thinking…"

    /** True when the app language is Arabic: explicit "ar"/"en" setting wins, "system" follows [systemLang]. */
    fun isArabic(pref: String, systemLang: String) = if (pref == "system") systemLang == "ar" else pref == "ar"

    fun of(tool: String, args: JsonObject, ar: Boolean): String {
        fun s(k: String) = (args[k] as? JsonPrimitive)?.takeIf { it.isString }?.content?.replace('\n', ' ')?.trim()?.takeIf { it.isNotEmpty() }
        fun n(k: String) = (args[k] as? JsonArray)?.size ?: 0
        fun pick(a: String, e: String) = if (ar) a else e
        return when (tool) {
            "tap", "double_tap", "long_press" -> pick("يضغط", "Tapping")
            "tap_element" -> s("query")?.let { pick("يضغط: $it", "Tapping: $it") } ?: pick("يضغط", "Tapping")
            "type_text", "type_into" -> pick("يكتب…", "Typing…")
            "swipe", "scroll", "drag", "pinch" -> pick("يمرّر", "Scrolling")
            "open_app" -> s("name")?.let { pick("يفتح: $it", "Opening $it") } ?: pick("يفتح تطبيق", "Opening app")
            "screenshot", "get_ui_tree", "find_elements" -> pick("ينظر للشاشة", "Looking")
            "draw", "path" -> pick("يرسم", "Drawing")
            "move_files", "copy_files" -> n("items").let { c -> if (tool == "move_files") pick("ينقل $c ملف", "Moving $c files") else pick("ينسخ $c ملف", "Copying $c files") }
            "list_files", "file_info" -> pick("يقرأ الملفات", "Reading files")
            "wait_for", "wait" -> pick("ينتظر…", "Waiting…")
            "batch" -> pick("ينفّذ ${n("actions")} خطوات", "Running ${n("actions")} steps")
            "press_key" -> s("key")?.let { pick("زر: $it", "Key: $it") } ?: pick("يضغط زر", "Pressing key")
            "device_info", "current_app", "list_apps" -> pick("يتعرّف على الجوال", "Checking phone")
            else -> tool
        }
    }
}
