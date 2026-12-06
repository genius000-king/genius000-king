package app.hands.mcp

import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonObject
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

    val firstText: String? get() = content.filterIsInstance<Content.Text>().firstOrNull()?.text
    val firstImage: Content.Image? get() = content.filterIsInstance<Content.Image>().firstOrNull()

    companion object {
        fun text(s: String) = ToolResult(listOf(Content.Text(s)))
        fun error(s: String) = ToolResult(listOf(Content.Text(s)), isError = true)
    }
}
