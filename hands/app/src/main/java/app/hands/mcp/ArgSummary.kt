package app.hands.mcp

import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive

/** Short, safe one-line summary of tool arguments for the Activity log (never full typed text > 40 chars). */
object ArgSummary {
    private const val MAX_STR = 40
    private const val MAX_TOTAL = 120

    fun summarize(args: JsonObject): String {
        val parts = ArrayList<String>()
        for ((k, v) in args) {
            if (k == "screenshot_after" || k == "observe_after") continue
            val s = when (v) {
                is JsonPrimitive -> if (v.isString) "\"" + clip(v.content) + "\"" else v.content
                is JsonArray -> "[${v.size}]"
                is JsonObject -> "{…}"
            }
            parts += "$k=$s"
        }
        val joined = parts.joinToString(" ")
        return if (joined.length > MAX_TOTAL) joined.take(MAX_TOTAL - 1) + "…" else joined
    }

    private fun clip(s: String): String {
        val oneLine = s.replace('\n', ' ')
        return if (oneLine.length > MAX_STR) oneLine.take(MAX_STR) + "…" else oneLine
    }
}
