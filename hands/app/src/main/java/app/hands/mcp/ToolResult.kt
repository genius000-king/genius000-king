package app.hands.mcp

import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive
import kotlinx.serialization.json.buildJsonObject
import kotlinx.serialization.json.put
import java.util.Base64

sealed interface Content {
    data class Text(val text: String) : Content
    class Image(val bytes: ByteArray, val mimeType: String) : Content
}

class ToolResult(val content: List<Content>, val isError: Boolean = false) {
    fun toJson(): JsonObject = buildJsonObject {
        put("content", JsonArray(content.map { c ->
            when (c) {
                is Content.Text -> buildJsonObject { put("type", "text"); put("text", c.text) }
                is Content.Image -> buildJsonObject {
                    put("type", "image"); put("data", Base64.getEncoder().encodeToString(c.bytes)); put("mimeType", c.mimeType)
                }
            }
        }))
        put("isError", isError)
    }

    /**
     * Writes the same JSON as [toJson] straight to [out] as UTF-8. Image bytes are Base64-encoded in 48 KB
     * slices, so no giant intermediate String/JsonElement is built for a large screenshot.
     */
    fun writeJson(out: java.io.OutputStream) {
        fun w(s: String) = out.write(s.toByteArray(Charsets.UTF_8))
        w("{\"content\":[")
        content.forEachIndexed { i, c ->
            if (i > 0) w(",")
            when (c) {
                is Content.Text -> { w("{\"type\":\"text\",\"text\":"); w(JsonPrimitive(c.text).toString()); w("}") }
                is Content.Image -> {
                    w("{\"type\":\"image\",\"data\":\"")
                    val enc = Base64.getEncoder()
                    var off = 0
                    while (off < c.bytes.size) {
                        val end = minOf(off + B64_SLICE, c.bytes.size) // multiple of 3 until the last slice: no mid-stream padding
                        out.write(enc.encode(c.bytes.copyOfRange(off, end)))
                        off = end
                    }
                    w("\",\"mimeType\":"); w(JsonPrimitive(c.mimeType).toString()); w("}")
                }
            }
        }
        w("],\"isError\":$isError}")
    }

    val hasImage: Boolean get() = content.any { it is Content.Image }

    val firstText: String? get() = content.filterIsInstance<Content.Text>().firstOrNull()?.text
    val firstImage: Content.Image? get() = content.filterIsInstance<Content.Image>().firstOrNull()

    companion object {
        private const val B64_SLICE = 48 * 1024 // divisible by 3
        fun text(s: String) = ToolResult(listOf(Content.Text(s)))
        fun error(s: String) = ToolResult(listOf(Content.Text(s)), isError = true)
    }
}
