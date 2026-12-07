package app.hands.mcp

import app.hands.core.log.EventLog
import app.hands.device.UiElement
import kotlinx.coroutines.test.runTest
import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.boolean
import kotlinx.serialization.json.int
import kotlinx.serialization.json.jsonArray
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonPrimitive
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test

class McpDispatcherTest {
    private lateinit var device: FakeDevice
    private lateinit var log: EventLog
    private lateinit var d: McpDispatcher

    @Before fun setUp() {
        device = FakeDevice()
        log = EventLog()
        d = McpDispatcher(ToolRegistry(device), log, "1.0")
    }

    private fun parse(s: String?) = JsonRpc.json.parseToJsonElement(s!!)
    private fun req(id: Int, method: String, params: String = "{}") = """{"jsonrpc":"2.0","id":$id,"method":"$method","params":$params}"""

    @Test fun initializeEchoesKnownVersionAndIssuesSession() = runTest {
        val o = d.handle(req(1, "initialize", """{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"t","version":"1"}}"""))
        assertEquals(200, o.status)
        assertNotNull(o.sessionId)
        val r = parse(o.body).jsonObject["result"]!!.jsonObject
        assertEquals("2025-03-26", r["protocolVersion"]!!.jsonPrimitive.content)
        assertEquals("hands", r["serverInfo"]!!.jsonObject["name"]!!.jsonPrimitive.content)
        assertFalse(r["capabilities"]!!.jsonObject["tools"]!!.jsonObject["listChanged"]!!.jsonPrimitive.boolean)
        assertTrue(r["instructions"]!!.jsonPrimitive.content.startsWith("You control a real Android phone"))
    }

    @Test fun initializeUnknownVersionFallsBack() = runTest {
        val o = d.handle(req(1, "initialize", """{"protocolVersion":"1999-01-01"}"""))
        assertEquals("2025-06-18", parse(o.body).jsonObject["result"]!!.jsonObject["protocolVersion"]!!.jsonPrimitive.content)
        val o2 = d.handle(req(1, "initialize", """{"protocolVersion":"2025-11-25"}"""))
        assertEquals("2025-11-25", parse(o2.body).jsonObject["result"]!!.jsonObject["protocolVersion"]!!.jsonPrimitive.content)
    }

    @Test fun notificationGets202() = runTest {
        val o = d.handle("""{"jsonrpc":"2.0","method":"notifications/initialized"}""")
        assertEquals(202, o.status); assertNull(o.body)
    }

    @Test fun pingAndUnknownMethod() = runTest {
        assertEquals("{}", parse(d.handle(req(5, "ping")).body).jsonObject["result"]!!.toString())
        val e = parse(d.handle(req(6, "nope")).body).jsonObject["error"]!!.jsonObject
        assertEquals(JsonRpc.METHOD_NOT_FOUND, e["code"]!!.jsonPrimitive.int)
    }

    @Test fun toolsListHasEverySpecTool() = runTest {
        val tools = parse(d.handle(req(2, "tools/list")).body).jsonObject["result"]!!.jsonObject["tools"]!!.jsonArray
        val names = tools.map { it.jsonObject["name"]!!.jsonPrimitive.content }.toSet()
        val spec = setOf(
            "device_info", "screenshot", "get_ui_tree", "find_elements", "tap", "tap_element", "double_tap", "long_press", "swipe",
            "scroll", "drag", "pinch", "type_text", "press_key", "open_app", "list_apps", "current_app", "wait", "list_files",
            "file_info", "move_files", "copy_files", "make_dir", "delete_files", "set_clipboard", "start_recording", "stop_recording", "draw", "path", "batch", "wait_for", "type_into",
        )
        assertEquals(spec, names)
        for (t in tools) {
            val o = t.jsonObject
            assertTrue(o["description"]!!.jsonPrimitive.content.length > 20)
            assertEquals("object", o["inputSchema"]!!.jsonObject["type"]!!.jsonPrimitive.content)
        }
        // action tools accept screenshot_after
        val tap = tools.first { it.jsonObject["name"]!!.jsonPrimitive.content == "tap" }.jsonObject["inputSchema"]!!.jsonObject
        assertTrue(tap["properties"]!!.jsonObject.containsKey("screenshot_after"))
        assertEquals(listOf("x", "y"), tap["required"]!!.jsonArray.map { it.jsonPrimitive.content })
    }

    @Test fun toolCallRunsDeviceAndLogs() = runTest {
        val o = d.handle(req(3, "tools/call", """{"name":"tap","arguments":{"x":10,"y":"20.5"}}"""))
        val r = parse(o.body).jsonObject["result"]!!.jsonObject
        assertFalse(r["isError"]!!.jsonPrimitive.boolean)
        assertTrue(r["content"]!!.jsonArray[0].jsonObject["text"]!!.jsonPrimitive.content.startsWith("Tapped\n⏱ "))
        assertEquals(listOf("tap 10.0,20.5"), device.calls)
        val ev = log.events.value.single()
        assertEquals("tap", ev.tool); assertTrue(ev.ok); assertEquals("x=10 y=\"20.5\"", ev.summary)
    }

    @Test fun deviceErrorBecomesIsError() = runTest {
        device.failTap = "Accessibility service is off."
        val r = parse(d.handle(req(3, "tools/call", """{"name":"tap","arguments":{"x":1,"y":2}}""")).body).jsonObject["result"]!!.jsonObject
        assertTrue(r["isError"]!!.jsonPrimitive.boolean)
        assertTrue(r["content"]!!.jsonArray[0].jsonObject["text"]!!.jsonPrimitive.content.startsWith("Accessibility service is off.\n⏱ "))
        assertFalse(log.events.value.single().ok)
    }

    @Test fun missingArgIsToolErrorNotProtocolError() = runTest {
        val r = parse(d.handle(req(3, "tools/call", """{"name":"tap","arguments":{"x":1}}""")).body).jsonObject["result"]!!.jsonObject
        assertTrue(r["isError"]!!.jsonPrimitive.boolean)
        assertTrue(r["content"]!!.jsonArray[0].jsonObject["text"]!!.jsonPrimitive.content.contains("'y'"))
    }

    @Test fun unknownToolIsInvalidParams() = runTest {
        val e = parse(d.handle(req(3, "tools/call", """{"name":"nuke"}""")).body).jsonObject["error"]!!.jsonObject
        assertEquals(JsonRpc.INVALID_PARAMS, e["code"]!!.jsonPrimitive.int)
    }

    @Test fun screenshotReturnsTextAndImage() = runTest {
        val r = parse(d.handle(req(4, "tools/call", """{"name":"screenshot","arguments":{"grid":true,"format":"png","max_side":800}}""")).body).jsonObject["result"]!!.jsonObject
        val c = r["content"]!!.jsonArray
        assertEquals("text", c[0].jsonObject["type"]!!.jsonPrimitive.content)
        assertTrue(c[0].jsonObject["text"]!!.jsonPrimitive.content.startsWith("Coordinate space: 100x200"))
        assertEquals("image", c[1].jsonObject["type"]!!.jsonPrimitive.content)
        assertEquals("image/jpeg", c[1].jsonObject["mimeType"]!!.jsonPrimitive.content)
        assertEquals("AQIDBA==", c[1].jsonObject["data"]!!.jsonPrimitive.content)
        assertEquals("screenshot grid=true fmt=png max=800 q=80", device.calls.single())
    }

    @Test fun screenshotAfterAppendsImageAndFailureIsGraceful() = runTest {
        var r = parse(d.handle(req(4, "tools/call", """{"name":"tap","arguments":{"x":1,"y":2,"screenshot_after":true}}""")).body).jsonObject["result"]!!.jsonObject
        assertEquals(3, r["content"]!!.jsonArray.size)
        device.screenshotFails = true
        r = parse(d.handle(req(4, "tools/call", """{"name":"tap","arguments":{"x":1,"y":2,"screenshot_after":true}}""")).body).jsonObject["result"]!!.jsonObject
        assertFalse(r["isError"]!!.jsonPrimitive.boolean)
        assertTrue(r["content"]!!.jsonArray.last().jsonObject["text"]!!.jsonPrimitive.content.contains("screenshot failed"))
    }

    @Test fun tapElementUsesCenter() = runTest {
        device.elements = listOf(UiElement(0, "Button", "Send", "", "send", intArrayOf(0, 0, 10, 10), 5, 5, "click"))
        val r = parse(d.handle(req(7, "tools/call", """{"name":"tap_element","arguments":{"query":"send"}}""")).body).jsonObject["result"]!!.jsonObject
        assertFalse(r["isError"]!!.jsonPrimitive.boolean)
        assertTrue(device.calls.contains("tap 5.0,5.0"))
        val miss = parse(d.handle(req(8, "tools/call", """{"name":"tap_element","arguments":{"query":"zzz"}}""")).body).jsonObject["result"]!!.jsonObject
        assertTrue(miss["isError"]!!.jsonPrimitive.boolean)
    }

    @Test fun pinchDirectionMapping() = runTest {
        d.handle(req(9, "tools/call", """{"name":"pinch","arguments":{"x":1,"y":2,"direction":"out"}}"""))
        d.handle(req(9, "tools/call", """{"name":"pinch","arguments":{"x":1,"y":2,"direction":"in"}}"""))
        assertEquals(listOf("pinch zoomIn=true", "pinch zoomIn=false"), device.calls)
    }

    @Test fun batchRequests() = runTest {
        val body = "[" + req(1, "ping") + "," + """{"jsonrpc":"2.0","method":"notifications/initialized"}""" + "," + req(2, "ping") + "]"
        val o = d.handle(body)
        assertEquals(2, (parse(o.body) as JsonArray).size)
        assertEquals(202, d.handle("""[{"jsonrpc":"2.0","method":"notifications/initialized"}]""").status)
    }

    @Test fun malformedJson() = runTest {
        val o = d.handle("{nope")
        assertEquals(400, o.status)
        assertEquals(JsonRpc.PARSE_ERROR, parse(o.body).jsonObject["error"]!!.jsonObject["code"]!!.jsonPrimitive.int)
    }

    @Test fun invalidRequestWithoutVersion() = runTest {
        val o = d.handle("""{"id":1,"method":"ping"}""")
        assertEquals(JsonRpc.INVALID_REQUEST, parse(o.body).jsonObject["error"]!!.jsonObject["code"]!!.jsonPrimitive.int)
    }

    @Test fun longTypedTextNeverFullyLogged() = runTest {
        val text = "a".repeat(100)
        d.handle(req(1, "tools/call", """{"name":"type_text","arguments":{"text":"$text"}}"""))
        val s = log.events.value.single().summary
        assertFalse(s.contains(text))
        assertTrue(s.contains("…"))
    }

    @Test fun fileToolsAndBatchError() = runTest {
        val r = parse(d.handle(req(1, "tools/call", """{"name":"list_files","arguments":{"path":"/DCIM"}}""")).body).jsonObject["result"]!!.jsonObject
        assertTrue(r["content"]!!.jsonArray[0].jsonObject["text"]!!.jsonPrimitive.content.contains("/DCIM/a.jpg"))
        val m = parse(d.handle(req(1, "tools/call", """{"name":"move_files","arguments":{"items":[{"from":"a","to":"b"}]}}""")).body).jsonObject["result"]!!.jsonObject
        assertFalse(m["isError"]!!.jsonPrimitive.boolean)
        assertTrue((m as JsonObject).isNotEmpty())
    }
}

class PauseTest {
    private fun req(id: Int, method: String, params: String = "{}") = """{"jsonrpc":"2.0","id":$id,"method":"$method","params":$params}"""

    @Test fun pausedRejectsToolCallsButProtocolStillWorks() = kotlinx.coroutines.test.runTest {
        val device = FakeDevice()
        var paused = true
        val d = McpDispatcher(ToolRegistry(device), EventLog(), "1.0", isPaused = { paused })
        fun parse(s: String?) = JsonRpc.json.parseToJsonElement(s!!).jsonObject["result"]!!.jsonObject

        for (tool in listOf("tap" to """{"x":1,"y":2}""", "screenshot" to "{}", "get_ui_tree" to "{}", "device_info" to "{}", "batch" to """{"actions":[{"tool":"wait","args":{"ms":1}}]}""")) {
            val r = parse(d.handle(req(1, "tools/call", """{"name":"${tool.first}","arguments":${tool.second}}""")).body)
            assertTrue(tool.first, r["isError"]!!.jsonPrimitive.boolean)
            assertTrue(r["content"]!!.jsonArray[0].jsonObject["text"]!!.jsonPrimitive.content.startsWith("Control is paused by the phone's owner"))
        }
        assertTrue(device.calls.isEmpty())
        // initialize / tools/list / ping keep working
        assertEquals(200, d.handle(req(2, "initialize", """{"protocolVersion":"2025-06-18"}""")).status)
        assertTrue(parse(d.handle(req(3, "tools/list")).body)["tools"]!!.jsonArray.isNotEmpty())
        assertEquals("{}", parse(d.handle(req(4, "ping")).body).toString())

        paused = false
        assertFalse(parse(d.handle(req(5, "tools/call", """{"name":"tap","arguments":{"x":1,"y":2}}""")).body)["isError"]!!.jsonPrimitive.boolean)
        assertEquals(listOf("tap 1.0,2.0"), device.calls)
    }
}
