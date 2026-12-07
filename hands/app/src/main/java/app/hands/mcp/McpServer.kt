package app.hands.mcp

import app.hands.core.log.EventLog
import app.hands.core.util.Token
import io.ktor.http.ContentType
import io.ktor.http.HttpHeaders
import io.ktor.http.HttpStatusCode
import io.ktor.server.application.ApplicationCall
import io.ktor.server.cio.CIO
import io.ktor.server.engine.EmbeddedServer
import io.ktor.server.engine.embeddedServer
import io.ktor.server.plugins.origin
import io.ktor.utils.io.readRemaining
import kotlinx.io.readByteArray
import io.ktor.server.request.receiveChannel
import io.ktor.server.request.header
import io.ktor.server.request.receiveText
import io.ktor.server.response.header
import io.ktor.server.response.respond
import io.ktor.server.response.respondBytesWriter
import io.ktor.server.response.respondOutputStream
import io.ktor.server.response.respondText
import io.ktor.server.routing.delete
import io.ktor.server.routing.get
import io.ktor.server.routing.options
import io.ktor.server.routing.post
import io.ktor.server.routing.route
import io.ktor.server.routing.routing
import java.net.ServerSocket

/** Ktor CIO HTTP front for the MCP dispatcher: routes, auth, CORS, failure rate limit (SPEC §3). */
class McpServer(
    private val port: Int,
    private val tokenProvider: () -> String,
    private val dispatcher: McpDispatcher,
    private val log: EventLog,
    private val version: String,
    private val live: LiveStream? = null,
    private val limiter: FailureLimiter = FailureLimiter(),
) {
    private var engine: EmbeddedServer<*, *>? = null

    /** Throws [java.net.BindException] with a readable message if the port is taken. */
    fun start() {
        try {
            ServerSocket().use { s -> s.reuseAddress = true; s.bind(java.net.InetSocketAddress(port)) }
        } catch (e: java.io.IOException) {
            throw java.net.BindException("Port $port is already in use or not allowed")
        }
        val e = embeddedServer(CIO, port = port, host = "0.0.0.0") { routing { install() } }
        e.start(wait = false)
        engine = e
    }

    fun stop() {
        val e = engine ?: return
        engine = null
        try { e.stop(100, 800) } catch (_: Throwable) {}
    }

    val isRunning get() = engine != null

    private fun io.ktor.server.routing.Routing.install() {
        get("/") {
            cors(call)
            call.respondText(StatusPage.html(version), ContentType.Text.Html)
        }
        route("/mcp/{token?}") {
            options { cors(call); call.respond(HttpStatusCode.NoContent) }
            post {
                val gate = authorize(call, call.parameters["token"])
                if (gate != null) return@post
                val len = call.request.header(HttpHeaders.ContentLength)?.toLongOrNull() ?: 0
                // Enforce the cap while reading too: chunked uploads carry no Content-Length.
                val body = if (len > MAX_BODY) null else call.receiveChannel().readRemaining(MAX_BODY + 1).readByteArray().let { if (it.size > MAX_BODY) null else it.decodeToString() }
                if (body == null) { call.respondText(JsonRpc.errorText(null, JsonRpc.INVALID_REQUEST, "Body too large"), ContentType.Application.Json, HttpStatusCode.PayloadTooLarge); return@post }
                log.noteRequest()
                val out = dispatcher.handle(body)
                out.sessionId?.let { call.response.header("Mcp-Session-Id", it) }
                val st = HttpStatusCode.fromValue(out.status)
                val w = out.writer
                if (w != null) call.respondOutputStream(ContentType.Application.Json, st) { w(this) }
                else if (out.body == null) call.respond(st) else call.respondText(out.body!!, ContentType.Application.Json, st)
            }
            get {
                cors(call)
                call.response.header(HttpHeaders.Allow, "POST, DELETE, OPTIONS")
                call.respond(HttpStatusCode.MethodNotAllowed)
            }
            delete {
                if (authorize(call, call.parameters["token"]) != null) return@delete
                call.respond(HttpStatusCode.OK)
            }
        }
        if (live != null) {
            route("/live/{token}") {
                get {
                    if (authorize(call, call.parameters["token"], bearer = false) != null) return@get
                    call.respondText(LiveStream.page(call.parameters["token"]!!), ContentType.Text.Html)
                }
                get("stream") {
                    if (authorize(call, call.parameters["token"], bearer = false) != null) return@get
                    if (!live.tryAcquire()) { call.respond(HttpStatusCode.TooManyRequests); return@get }
                    call.respondBytesWriter(ContentType.parse("multipart/x-mixed-replace; boundary=frame")) { live.pump(this) }
                }
                get("events") {
                    if (authorize(call, call.parameters["token"], bearer = false) != null) return@get
                    val since = call.request.queryParameters["since"]?.toLongOrNull() ?: 0
                    call.respondText(live.events(since), ContentType.Application.Json)
                }
            }
        }
    }

    private fun cors(call: ApplicationCall) {
        val h = call.response
        h.header("Access-Control-Allow-Origin", "*")
        h.header("Access-Control-Allow-Headers", "Authorization, Content-Type, Mcp-Session-Id, Mcp-Protocol-Version")
        h.header("Access-Control-Allow-Methods", "POST, GET, DELETE, OPTIONS")
        h.header("Access-Control-Expose-Headers", "Mcp-Session-Id")
    }

    private fun clientIp(call: ApplicationCall): String {
        return ClientIp.resolve(call.request.origin.remoteHost, call.request.header("X-Forwarded-For"))
    }

    /** Returns non-null (and has already responded) if the request was rejected. */
    private suspend fun authorize(call: ApplicationCall, pathToken: String?, bearer: Boolean = true): Unit? {
        cors(call)
        val ip = clientIp(call)
        val wait = limiter.retryAfterMs(ip)
        if (wait > 0) {
            call.response.header(HttpHeaders.RetryAfter, ((wait + 999) / 1000).toString())
            call.respondText(JsonRpc.errorText(null, JsonRpc.RATE_LIMITED, "Too many failed attempts. Try again later."), ContentType.Application.Json, HttpStatusCode.TooManyRequests)
            return Unit
        }
        val provided = pathToken?.takeIf { it.isNotEmpty() }
            ?: if (bearer) call.request.header(HttpHeaders.Authorization)?.removePrefix("Bearer ")?.trim() else null
        if (!Token.matches(tokenProvider(), provided)) {
            limiter.recordFailure(ip)
            call.response.header(HttpHeaders.WWWAuthenticate, "Bearer")
            call.respondText(JsonRpc.errorText(null, JsonRpc.UNAUTHORIZED, "Unauthorized"), ContentType.Application.Json, HttpStatusCode.Unauthorized)
            return Unit
        }
        return null
    }

    companion object { const val MAX_BODY = 4L * 1024 * 1024 }
}
