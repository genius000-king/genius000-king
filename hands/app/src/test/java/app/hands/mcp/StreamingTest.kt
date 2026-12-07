package app.hands.mcp

import kotlinx.serialization.json.jsonArray
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonPrimitive
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.ByteArrayOutputStream

class StreamingTest {
    @Test fun writeJsonMatchesToJsonForLargeImagesAndTrickyText() {
        for (size in listOf(0, 1, 2, 3, 49151, 49152, 49153, 150_000)) {
            val bytes = ByteArray(size) { (it * 31).toByte() }
            val r = ToolResult(listOf(Content.Text("line1\n\"quoted\" \\ é ✓"), Content.Image(bytes, "image/jpeg")))
            val out = ByteArrayOutputStream().also { r.writeJson(it) }.toByteArray().decodeToString()
            assertEquals("size $size", r.toJson(), JsonRpc.json.parseToJsonElement(out))
        }
    }

    @Test fun dispatcherStreamsScreenshotsAndStillExposesBody() = kotlinx.coroutines.test.runTest {
        val d = McpDispatcher(ToolRegistry(FakeDevice()), app.hands.core.log.EventLog(), "1.0")
        val o = d.handle("""{"jsonrpc":"2.0","id":"abc","method":"tools/call","params":{"name":"screenshot","arguments":{}}}""")
        assertTrue(o.writer != null)
        val j = JsonRpc.json.parseToJsonElement(o.body!!).jsonObject
        assertEquals("abc", j["id"]!!.jsonPrimitive.content)
        assertEquals("AQIDBA==", j["result"]!!.jsonObject["content"]!!.jsonArray[1].jsonObject["data"]!!.jsonPrimitive.content)
        // non-image results stay plain text bodies
        val t = d.handle("""{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"device_info","arguments":{}}}""")
        assertEquals(null, t.writer)
    }
}
