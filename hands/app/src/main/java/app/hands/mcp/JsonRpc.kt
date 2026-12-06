package app.hands.mcp

import kotlinx.serialization.json.Json
import kotlinx.serialization.json.JsonElement
import kotlinx.serialization.json.JsonNull
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive
import kotlinx.serialization.json.buildJsonObject
import kotlinx.serialization.json.put

/** Minimal JSON-RPC 2.0 helpers (hand-rolled per SPEC §3). */
object JsonRpc {
    val json = Json { ignoreUnknownKeys = true; encodeDefaults = true }

    const val PARSE_ERROR = -32700
    const val INVALID_REQUEST = -32600
    const val METHOD_NOT_FOUND = -32601
    const val INVALID_PARAMS = -32602
    const val INTERNAL_ERROR = -32603
    const val UNAUTHORIZED = -32001
    const val RATE_LIMITED = -32002

    fun result(id: JsonElement?, result: JsonElement): JsonObject = buildJsonObject {
        put("jsonrpc", "2.0")
        put("id", id ?: JsonNull)
        put("result", result)
    }

    fun error(id: JsonElement?, code: Int, message: String): JsonObject = buildJsonObject {
        put("jsonrpc", "2.0")
        put("id", id ?: JsonNull)
        put("error", buildJsonObject { put("code", code); put("message", message) })
    }

    fun errorText(id: JsonElement?, code: Int, message: String): String = error(id, code, message).toString()

    fun str(s: String): JsonPrimitive = JsonPrimitive(s)
}
