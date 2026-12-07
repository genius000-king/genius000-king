package app.hands.mcp

import app.hands.core.log.EventLog
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import java.net.HttpURLConnection
import java.net.ServerSocket
import java.net.URL

/** Real Ktor CIO server on a loopback port, driven with plain HTTP. */
class McpServerHttpTest {
    private val token = "tok-123456789"
    private lateinit var server: McpServer
    private var port = 0
    private val log = EventLog()

    private class Resp(val code: Int, val body: String, val headers: Map<String, List<String>>)

    @Before fun up() {
        port = ServerSocket(0).use { it.localPort }
        server = McpServer(port, { token }, McpDispatcher(ToolRegistry(FakeDevice()), log, "1.0"), log, "1.0")
        server.start()
    }

    @After fun down() = server.stop()

    private fun http(method: String, path: String, body: String? = null, headers: Map<String, String> = emptyMap()): Resp {
        val c = URL("http://127.0.0.1:$port$path").openConnection() as HttpURLConnection
        c.requestMethod = method
        headers.forEach { (k, v) -> c.setRequestProperty(k, v) }
        if (body != null) { c.doOutput = true; c.setRequestProperty("Content-Type", "application/json"); c.outputStream.use { it.write(body.toByteArray()) } }
        val code = c.responseCode
        val text = (if (code >= 400) c.errorStream else c.inputStream)?.bufferedReader()?.readText().orEmpty()
        return Resp(code, text, c.headerFields.entries.filter { e -> e.key != null }.associate { e -> e.key to e.value })
    }

    private val ping = """{"jsonrpc":"2.0","id":1,"method":"ping"}"""

    @Test fun tokenInPathWorks() {
        val r = http("POST", "/mcp/$token", ping)
        assertEquals(200, r.code); assertTrue(r.body.contains("\"result\""))
        assertEquals("*", r.headers.entries.first { it.key.equals("Access-Control-Allow-Origin", true) }.value.first())
    }

    @Test fun bearerHeaderWorksOnPlainMcp() {
        assertEquals(200, http("POST", "/mcp", ping, mapOf("Authorization" to "Bearer $token")).code)
        assertEquals(200, http("POST", "/mcp/", ping, mapOf("Authorization" to "Bearer $token")).code)
    }

    @Test fun missingOrWrongTokenIs401JsonRpc() {
        val r = http("POST", "/mcp", ping)
        assertEquals(401, r.code); assertTrue(r.body.contains("\"error\""))
        assertEquals(401, http("POST", "/mcp/wrong", ping).code)
    }

    @Test fun initializeIssuesSessionHeader() {
        val r = http("POST", "/mcp/$token", """{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18"}}""")
        assertNotNull(r.headers.entries.firstOrNull { it.key.equals("Mcp-Session-Id", true) })
    }

    @Test fun notificationIs202() {
        assertEquals(202, http("POST", "/mcp/$token", """{"jsonrpc":"2.0","method":"notifications/initialized"}""").code)
    }

    @Test fun getIs405AndDeleteIs200AndOptionsPreflight() {
        assertEquals(405, http("GET", "/mcp/$token").code)
        assertEquals(200, http("DELETE", "/mcp/$token").code)
        assertEquals(204, http("OPTIONS", "/mcp").code)
    }

    @Test fun statusPageHasNoToken() {
        val r = http("GET", "/")
        assertEquals(200, r.code)
        assertTrue(!r.body.contains(token))
        assertTrue(r.body.contains("Hands"))
    }

    @Test fun tenFailuresThen429EvenForValidToken() {
        repeat(10) { assertEquals(401, http("POST", "/mcp/bad$it", ping).code) }
        val r = http("POST", "/mcp/$token", ping)
        assertEquals(429, r.code)
        assertTrue(r.headers.keys.any { it.equals("Retry-After", true) })
    }

    @Test fun toolCallOverHttp() {
        val r = http("POST", "/mcp/$token", """{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"current_app","arguments":{}}}""")
        assertEquals(200, r.code); assertTrue(r.body.contains("Chrome"))
        assertEquals(1, log.events.value.size)
    }

    @Test fun portInUseGivesReadableError() {
        val busy = ServerSocket(0)
        try {
            val s2 = McpServer(busy.localPort, { token }, McpDispatcher(ToolRegistry(FakeDevice()), log, "1.0"), log, "1.0")
            val e = runCatching { s2.start() }.exceptionOrNull()
            assertTrue(e is java.net.BindException && e.message!!.contains("already in use"))
        } finally { busy.close() }
    }

    @Test fun streamedScreenshotIsValidJsonAndConnectionIsKeptAlive() {
        val r = http("POST", "/mcp/$token", """{"jsonrpc":"2.0","id":9,"method":"tools/call","params":{"name":"screenshot","arguments":{}}}""")
        assertEquals(200, r.code)
        assertTrue(r.body.contains("\"data\":\"AQIDBA==\""))
        val conn = r.headers.entries.firstOrNull { it.key.equals("Connection", true) }?.value?.joinToString()
        assertTrue("server must not force Connection: close, got $conn", conn == null || !conn.equals("close", true))
        // a second request on the same pooled connection still works
        assertEquals(200, http("POST", "/mcp/$token", ping).code)
    }
}
