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
class DispatchOutcome(
    val status: Int,
    private val bodyText: String?,
    val sessionId: String? = null,
    /** Set for large responses (screenshots): writes the JSON straight to the socket stream, no big String. */
    val writer: ((java.io.OutputStream) -> Unit)? = null,
) {
    /** The JSON body as text (materialised on demand for streamed outcomes; used by tests and the plain path). */
    val body: String? by lazy { bodyText ?: writer?.let { w -> java.io.ByteArrayOutputStream().also(w).toByteArray().decodeToString() } }
}

/** Collects the streaming writer chosen while handling one request. */
private class StreamSink { var writer: ((java.io.OutputStream) -> Unit)? = null }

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
    /** True while the phone's owner has paused AI control: tool calls are refused, the protocol still answers. */
    private val isPaused: () -> Boolean = { false },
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
                val sink = StreamSink()
                val r = handleOne(root, sink) { session = it }
                val w = sink.writer
                when {
                    r == null -> DispatchOutcome(202, null)
                    w != null -> DispatchOutcome(200, null, session, w)
                    else -> DispatchOutcome(200, r.toString(), session)
                }
            }
            is JsonArray -> {
                if (root.isEmpty()) return DispatchOutcome(400, JsonRpc.errorText(null, JsonRpc.INVALID_REQUEST, "Empty batch"))
                var session: String? = null
                val out = ArrayList<JsonElement>()
                for (el in root) {
                    val o = el as? JsonObject
                    val r = if (o == null) JsonRpc.error(null, JsonRpc.INVALID_REQUEST, "Invalid Request") else handleOne(o, null) { session = it }
                    if (r != null) out += r
                }
                if (out.isEmpty()) DispatchOutcome(202, null) else DispatchOutcome(200, JsonArray(out).toString(), session)
            }
            else -> DispatchOutcome(400, JsonRpc.errorText(null, JsonRpc.INVALID_REQUEST, "Invalid Request"))
        }
    }

    /** Returns the response object, or null for notifications. */
    private suspend fun handleOne(req: JsonObject, sink: StreamSink?, onSession: (String) -> Unit): JsonObject? {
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
            "tools/call" -> callTool(id, params, sink)
            else -> JsonRpc.error(id, JsonRpc.METHOD_NOT_FOUND, "Method not found: $method")
        }
    }

    private suspend fun callTool(id: JsonElement?, params: JsonObject, sink: StreamSink?): JsonObject {
        val name = (params["name"] as? JsonPrimitive)?.contentOrNull
            ?: return JsonRpc.error(id, JsonRpc.INVALID_PARAMS, "Missing tool name")
        if (registry.find(name) == null) return JsonRpc.error(id, JsonRpc.INVALID_PARAMS, "Unknown tool: $name")
        val args = when (val a = params["arguments"]) {
            null, JsonNull -> JsonObject(emptyMap())
            is JsonObject -> a
            else -> return JsonRpc.error(id, JsonRpc.INVALID_PARAMS, "arguments must be an object")
        }
        val t0 = clock()
        val result = if (isPaused()) ToolResult.error(PAUSED_MESSAGE) else try {
            deviceLock.withLock { withTimeout(toolTimeoutMs) { if (isPaused()) ToolResult.error(PAUSED_MESSAGE) else registry.call(name, args) } }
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
            error = if (result.isError) result.firstText?.substringBefore("\n⏱")?.take(200) else null,
            thumbnail = thumb,
        )
        if (sink != null && result.hasImage) {
            val idText = (id ?: JsonNull).toString()
            sink.writer = { out ->
                out.write("{\"jsonrpc\":\"2.0\",\"id\":$idText,\"result\":".toByteArray(Charsets.UTF_8))
                result.writeJson(out)
                out.write('}'.code)
            }
            return JsonObject(emptyMap()) // placeholder: the sink carries the real body
        }
        return JsonRpc.result(id, result.toJson())
    }

    companion object {
        const val PAUSED_MESSAGE = "Control is paused by the phone's owner. Wait or ask them to resume."
        val SUPPORTED_VERSIONS = listOf("2025-11-25", "2025-06-18", "2025-03-26")

        const val INSTRUCTIONS =
            "You control a real Android phone through touch. Workflow: call `screenshot` (and `get_ui_tree` when you need\n" +
                "exact targets) → act with tap/swipe/type_text/press_key → verify with another screenshot. All coordinates are\n" +
                "in screenshot image space. Prefer element centers from get_ui_tree (`c`) over guessing from pixels.\n" +
                "Speed: every call costs a network round trip, so prefer `batch` for known multi-step sequences (e.g. a run of\n" +
                "taps), `draw` / `path` for drawings (many strokes in one call), and `get_ui_tree format=text_only` to read\n" +
                "page/list content cheaply (works for WebViews). Act fast: chain known steps in `batch`, verify with\n" +
                "observe_after=\"ui\" (instant) and only take screenshots when visual details matter. Use `settle=\"none\"`\n" +
                "on steps you will verify later; `open_app` accepts `then` steps. Call `screenshot max_side=1080` once to make\n" +
                "every later screenshot smaller and faster (it also sets the coordinate space).\n" +
                "The screen may change between calls; re-observe before critical taps. Destructive file deletes go to a trash\n" +
                "folder. The user sees a marker for every touch you make."
    }
}
