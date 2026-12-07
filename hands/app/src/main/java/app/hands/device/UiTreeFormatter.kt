package app.hands.device

import kotlinx.serialization.json.add
import kotlinx.serialization.json.buildJsonObject
import kotlinx.serialization.json.put
import kotlinx.serialization.json.putJsonArray

/** One emitted accessibility node, already converted to image space. Pure data: unit-testable on JVM. */
data class UiNodeData(
    val index: Int,
    val depth: Int,
    val cls: String,
    val text: String,
    val desc: String,
    val id: String,
    val l: Int, val t: Int, val r: Int, val b: Int,
    val flags: List<String>,
    val windowPkg: String,
    /** hintText / stateDescription (placeholders, "Checked", ...); empty when absent. */
    val extra: String = "",
) {
    val cx get() = (l + r) / 2
    val cy get() = (t + b) / 2
    fun toElement() = UiElement(index, cls, text, desc, id, intArrayOf(l, t, r, b), cx, cy, flags.joinToString(","))
}

object UiTreeFormatter {
    const val MAX_NODES = 400

    private fun q(s: String): String = "\"" + s.replace("\\", "\\\\").replace("\"", "\\\"").replace("\n", "\\n") + "\""

    fun outline(nodes: List<UiNodeData>, truncated: Boolean, mapperNote: String, limit: Int = MAX_NODES): String {
        val sb = StringBuilder()
        sb.append(mapperNote).append('\n')
        var lastWin: String? = null
        for (n in nodes) {
            if (n.windowPkg != lastWin) { sb.append("# ").append(n.windowPkg).append('\n'); lastWin = n.windowPkg }
            sb.append("  ".repeat(n.depth.coerceAtMost(8)))
            sb.append('[').append(n.index).append("] ").append(n.cls)
            if (n.text.isNotEmpty()) sb.append(' ').append(q(n.text.take(160)))
            if (n.desc.isNotEmpty() && n.desc != n.text) sb.append(" desc=").append(q(n.desc.take(120)))
            if (n.extra.isNotEmpty()) sb.append(" hint=").append(q(n.extra.take(120)))
            if (n.id.isNotEmpty()) sb.append(" id=").append(n.id)
            sb.append(" c=").append(n.cx).append(',').append(n.cy)
            sb.append(" b=").append(n.l).append(',').append(n.t).append(',').append(n.r).append(',').append(n.b)
            if (n.flags.isNotEmpty()) sb.append(' ').append(n.flags.joinToString(","))
            sb.append('\n')
        }
        if (nodes.isEmpty()) sb.append("(no visible elements)\n")
        if (truncated) sb.append("… truncated at $limit nodes. Raise max_nodes (up to 1500), or use find_elements / scroll for the rest.\n")
        return sb.toString().trimEnd()
    }

    /** Just the visible texts with centers, one per line, in reading (tree) order; duplicates collapsed. */
    fun textOnly(nodes: List<UiNodeData>, truncated: Boolean, mapperNote: String, limit: Int = MAX_NODES): String {
        val sb = StringBuilder(mapperNote).append('\n')
        var lastKey: String? = null
        var count = 0
        for (n in nodes) {
            val t = listOf(n.text, n.desc, n.extra).firstOrNull { it.isNotBlank() }?.trim() ?: continue
            val line = q(t.take(300)) + " c=" + n.cx + "," + n.cy
            if (line == lastKey) continue
            lastKey = line
            sb.append(line).append('\n'); count++
        }
        if (count == 0) sb.append("(no visible text; try screenshot)\n")
        if (truncated) sb.append("… truncated at $limit nodes. Scroll and call again, or raise max_nodes (up to 1500).\n")
        return sb.toString().trimEnd()
    }

    fun json(nodes: List<UiNodeData>, truncated: Boolean, mapperNote: String): String {
        val root = buildJsonObject {
            put("note", mapperNote)
            put("truncated", truncated)
            putJsonArray("nodes") {
                for (n in nodes) add(
                    buildJsonObject {
                        put("i", n.index)
                        put("cls", n.cls)
                        if (n.text.isNotEmpty()) put("text", n.text)
                        if (n.desc.isNotEmpty()) put("desc", n.desc)
                        if (n.extra.isNotEmpty()) put("hint", n.extra)
                        if (n.id.isNotEmpty()) put("id", n.id)
                        putJsonArray("b") { add(n.l); add(n.t); add(n.r); add(n.b) }
                        putJsonArray("c") { add(n.cx); add(n.cy) }
                        if (n.flags.isNotEmpty()) put("flags", n.flags.joinToString(","))
                        put("pkg", n.windowPkg)
                    },
                )
            }
        }
        return root.toString()
    }
}
