package app.hands.mcp

import app.hands.core.log.EventLog
import kotlinx.coroutines.TimeoutCancellationException
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withTimeout
import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonElement
import kotlinx.serialization.json.JsonNull
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive
import kotlinx.serialization.json.buildJsonObject
import kotlinx.serialization.json.contentOrNull
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.put
import kotlinx.serialization.json.putJsonArray
import kotlinx.serialization.json.putJsonObject
import java.util.UUID

/** Result of handling one HTTP body: status, JSON body (null = empty), optional new session id. */
class DispatchOutcome(val status: Int, val body: String?, val sessionId: String? = null)

/**
 * Pure JSON-RPC 2.0 / MCP dispatch (initialize, ping, tools/list, tools/call), independent of the
 * HTTP layer so it is unit-testable with a fake device.
 */
class McpDispatcher(
    private val registry: ToolRegistry,
    private val log: EventLog,
    private val version: String,
    private val thumbnail: (ByteArray) -> ByteArray? = { null },
    private val clock: () -> Long = System::currentTimeMillis,
    private val toolTimeoutMs: Long = 120_000,
) {
    /** One phone: tool calls from several clients are executed one at a time. */
    private val deviceLock = Mutex()

    suspend fun handle(body: String): DispatchOutcome {
        val root = try { JsonRpc.json.parseToJsonElement(body) } catch (_: Exception) {
            return DispatchOutcome(400, JsonRpc.errorText(null, JsonRpc.PARSE_ERROR, "Parse error"))
        }
        return when (root) {
            is JsonObject -> {
                var session: String? = null
                val r = handleOne(root) { session = it }
                if (r == null) DispatchOutcome(202, null) else DispatchOutcome(200, r.toString(), session)
            }
            is JsonArray -> {
                if (root.isEmpty()) return DispatchOutcome(400, JsonRpc.errorText(null, JsonRpc.INVALID_REQUEST, "Empty batch"))
                var session: String? = null
                val out = ArrayList<JsonElement>()
                for (el in root) {
                    val o = el as? JsonObject
                    val r = if (o == null) JsonRpc.error(null, JsonRpc.INVALID_REQUEST, "Invalid Request") else handleOne(o) { session = it }
                    if (r != null) out += r
                }
                if (out.isEmpty()) DispatchOutcome(202, null) else DispatchOutcome(200, JsonArray(out).toString(), session)
            }
            else -> DispatchOutcome(400, JsonRpc.errorText(null, JsonRpc.INVALID_REQUEST, "Invalid Request"))
        }
    }

    /** Returns the response object, or null for notifications. */
    private suspend fun handleOne(req: JsonObject, onSession: (String) -> Unit): JsonObject? {
        val id: JsonElement? = req["id"]
        val isNotification = id == null
        val method = (req["method"] as? JsonPrimitive)?.contentOrNull
        if (method == null || req["jsonrpc"]?.let { (it as? JsonPrimitive)?.contentOrNull } != "2.0") {
            return if (isNotification) null else JsonRpc.error(id, JsonRpc.INVALID_REQUEST, "Invalid Request")
        }
        val params = req["params"] as? JsonObject ?: JsonObject(emptyMap())
        if (isNotification) return null // notifications (initialized, cancelled, ...) need no reply

        return when (method) {
            "initialize" -> {
                val asked = (params["protocolVersion"] as? JsonPrimitive)?.contentOrNull
                val v = if (asked in SUPPORTED_VERSIONS) asked!! else "2025-06-18"
                onSession(UUID.randomUUID().toString())
                JsonRpc.result(id, buildJsonObject {
                    put("protocolVersion", v)
                    putJsonObject("capabilities") { putJsonObject("tools") { put("listChanged", false) } }
                    putJsonObject("serverInfo") { put("name", "hands"); put("version", version) }
                    put("instructions", INSTRUCTIONS)
                })
            }
            "ping" -> JsonRpc.result(id, JsonObject(emptyMap()))
            "tools/list" -> JsonRpc.result(id, buildJsonObject {
                putJsonArray("tools") {
                    for (t in registry.tools) add(buildJsonObject {
                        put("name", t.name)
                        put("description", t.description)
                        put("inputSchema", t.schema)
                    })
                }
            })
            "tools/call" -> callTool(id, params)
            else -> JsonRpc.error(id, JsonRpc.METHOD_NOT_FOUND, "Method not found: $method")
        }
    }

    private suspend fun callTool(id: JsonElement?, params: JsonObject): JsonObject {
        val name = (params["name"] as? JsonPrimitive)?.contentOrNull
            ?: return JsonRpc.error(id, JsonRpc.INVALID_PARAMS, "Missing tool name")
        if (registry.find(name) == null) return JsonRpc.error(id, JsonRpc.INVALID_PARAMS, "Unknown tool: $name")
        val args = when (val a = params["arguments"]) {
            null, JsonNull -> JsonObject(emptyMap())
            is JsonObject -> a
            else -> return JsonRpc.error(id, JsonRpc.INVALID_PARAMS, "arguments must be an object")
        }
        val t0 = clock()
        val result = try {
            deviceLock.withLock { withTimeout(toolTimeoutMs) { registry.call(name, args) } }
        } catch (_: TimeoutCancellationException) {
            ToolResult.error("Tool '$name' timed out after ${toolTimeoutMs / 1000}s")
        }
        val took = clock() - t0
        val thumb = if (name == "screenshot" && !result.isError) result.firstImage?.let { thumbnail(it.bytes) } else null
        log.add(
            tool = name,
            summary = ArgSummary.summarize(args),
            durationMs = took,
            ok = !result.isError,
            error = if (result.isError) result.firstText?.take(200) else null,
            thumbnail = thumb,
        )
        return JsonRpc.result(id, result.toJson())
    }

    companion object {
        val SUPPORTED_VERSIONS = listOf("2025-11-25", "2025-06-18", "2025-03-26")

        const val INSTRUCTIONS =
            "You control a real Android phone through touch. Workflow: call `screenshot` (and `get_ui_tree` when you need\n" +
                "exact targets) → act with tap/swipe/type_text/press_key → verify with another screenshot. All coordinates are\n" +
                "in screenshot image space. Prefer element centers from get_ui_tree (`c`) over guessing from pixels.\n" +
                "The screen may change between calls; re-observe before critical taps. Destructive file deletes go to a trash\n" +
                "folder. The user sees a marker for every touch you make."
    }
}
