package app.hands.mcp

import app.hands.device.SettleMode
import kotlinx.coroutines.test.runTest
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.boolean
import kotlinx.serialization.json.jsonArray
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonPrimitive
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class BatchDrawToolsTest {
    private val device = FakeDevice()
    private val reg = ToolRegistry(device)

    private suspend fun call(name: String, json: String) = reg.call(name, JsonRpc.json.parseToJsonElement(json) as JsonObject)

    // ---- draw / path
    @Test fun drawPassesAllStrokesInOneDeviceCall() = runTest {
        val r = call("draw", """{"strokes":[[[1,2],[3,4],[5,6]],[[7,8],[9,10]]],"duration_ms_per_stroke":90}""")
        assertFalse(r.isError)
        assertEquals(listOf("draw 2 5 90"), device.calls)
    }

    @Test fun drawDefaultsTo120msAndAcceptsObjectPoints() = runTest {
        call("draw", """{"strokes":[[{"x":1,"y":2},{"x":3,"y":4}]]}""")
        assertEquals("draw 1 2 120", device.calls.single())
    }

    @Test fun drawRejectsTooManyStrokesAndPoints() = runTest {
        val many = (1..201).joinToString(",") { "[[0,0],[1,1]]" }
        val r = call("draw", """{"strokes":[$many]}""")
        assertTrue(r.isError); assertTrue(r.firstText!!.contains("200"))
        val pts = (1..2001).joinToString(",") { "[1,1]" }
        val r2 = call("draw", """{"strokes":[[$pts]]}""")
        assertTrue(r2.isError); assertTrue(r2.firstText!!.contains("2000"))
        assertTrue(device.calls.isEmpty())
    }

    @Test fun drawRejectsMalformedPoints() = runTest {
        assertTrue(call("draw", """{"strokes":[[[1]]]}""").isError)
        assertTrue(call("draw", """{"strokes":"x"}""").isError)
        assertTrue(call("draw", """{}""").isError)
    }

    @Test fun pathIsOneStroke() = runTest {
        call("path", """{"points":[[1,1],[2,2],[3,3]],"duration_ms":500}""")
        assertEquals("draw 1 3 500", device.calls.single())
    }

    // ---- batch
    @Test fun batchRunsStepsInOrderWithOneLinePerStep() = runTest {
        val r = call("batch", """{"actions":[{"tool":"tap","args":{"x":1,"y":2}},{"tool":"press_key","args":{"key":"home"}},{"tool":"wait","args":{"ms":5}}]}""")
        assertFalse(r.isError)
        assertEquals(listOf("tap 1.0,2.0", "key home", "wait 5"), device.calls)
        val lines = r.firstText!!.lines()
        assertTrue(lines[0].startsWith("1. tap OK"))
        assertTrue(lines[1].startsWith("2. press_key OK"))
        assertTrue(lines[2].startsWith("3. wait OK"))
    }

    @Test fun batchUsesShortAutoSettleAndStepCanOverride() = runTest {
        call("batch", """{"actions":[{"tool":"tap","args":{"x":1,"y":2}}]}""")
        assertEquals(SettleMode.Auto, device.lastSettle!!.mode)
        assertEquals(150L, device.lastSettle!!.quietMs)
        call("batch", """{"actions":[{"tool":"tap","args":{"x":1,"y":2,"settle":"none"}}]}""")
        assertEquals(SettleMode.None, device.lastSettle!!.mode)
    }

    @Test fun batchStopsOnErrorByDefaultButCanContinue() = runTest {
        device.failTap = "boom"
        var r = call("batch", """{"actions":[{"tool":"tap","args":{"x":1,"y":2}},{"tool":"press_key","args":{"key":"back"}}]}""")
        assertEquals(listOf("tap 1.0,2.0"), device.calls)
        assertTrue(r.firstText!!.contains("1. tap FAILED"))
        assertTrue(r.firstText!!.contains("Stopped"))
        assertTrue(r.isError)
        device.calls.clear()
        r = call("batch", """{"actions":[{"tool":"tap","args":{"x":1,"y":2}},{"tool":"press_key","args":{"key":"back"}}],"stop_on_error":false}""")
        assertEquals(listOf("tap 1.0,2.0", "key back"), device.calls)
        assertFalse(r.isError)
        assertTrue(r.firstText!!.contains("2. press_key OK"))
    }

    @Test fun batchRejectsUnknownNestedAndTooManyActions() = runTest {
        var r = call("batch", """{"actions":[{"tool":"screenshot","args":{}}]}""")
        assertTrue(r.isError); assertTrue(r.firstText!!.contains("screenshot"))
        r = call("batch", """{"actions":[{"tool":"batch","args":{"actions":[]}}]}""")
        assertTrue(r.isError)
        val many = (1..51).joinToString(",") { """{"tool":"wait","args":{"ms":0}}""" }
        r = call("batch", """{"actions":[$many]}""")
        assertTrue(r.isError); assertTrue(r.firstText!!.contains("50"))
        assertTrue(device.calls.isEmpty())
        assertTrue(call("batch", """{"actions":[]}""").isError)
    }

    @Test fun batchScreenshotAfterAppendsOneImageAtTheEnd() = runTest {
        val r = call("batch", """{"actions":[{"tool":"tap","args":{"x":1,"y":2,"screenshot_after":true}},{"tool":"tap","args":{"x":3,"y":4}}],"screenshot_after":true}""")
        assertEquals(1, device.calls.count { it.startsWith("screenshot") })
        assertEquals(3, r.content.size) // text + coordinate text + image
        assertNotNull(r.firstImage)
    }

    @Test fun batchSupportsDraw() = runTest {
        val r = call("batch", """{"actions":[{"tool":"draw","args":{"strokes":[[[1,1],[2,2]]]}}]}""")
        assertFalse(r.isError)
        assertEquals("draw 1 2 120", device.calls.single())
    }

    // ---- settle arg
    @Test fun settleArgIsAcceptedAndValidated() = runTest {
        call("tap", """{"x":1,"y":2,"settle":"none"}""")
        assertEquals(SettleMode.None, device.lastSettle!!.mode)
        call("tap", """{"x":1,"y":2}""")
        assertNull(device.lastSettle)
        val bad = call("tap", """{"x":1,"y":2,"settle":"later"}""")
        assertTrue(bad.isError)
    }

    @Test fun schemasExposeNewArgs() {
        fun props(n: String) = reg.find(n)!!.schema["properties"]!!.jsonObject
        assertTrue(props("tap").containsKey("settle"))
        assertTrue(props("draw").containsKey("strokes"))
        assertTrue(props("batch").containsKey("actions"))
        assertTrue(props("get_ui_tree").containsKey("max_nodes"))
        assertTrue(props("screenshot").containsKey("quality"))
        assertEquals("text_only", props("get_ui_tree")["format"]!!.jsonObject["enum"]!!.jsonArray[2].jsonPrimitive.content)
    }

    @Test fun uiTreeMaxNodesDefaultAndClamp() = runTest {
        call("get_ui_tree", """{}""")
        call("get_ui_tree", """{"max_nodes":99999,"format":"text_only"}""")
        call("get_ui_tree", """{"max_nodes":5}""")
        assertEquals(listOf("tree outline false 400", "tree text_only false 1500", "tree outline false 5"), device.calls)
    }

    @Test fun screenshotQualityIsClamped() = runTest {
        call("screenshot", """{"quality":0}""")
        call("screenshot", """{"quality":55}""")
        call("screenshot", """{"quality":500}""")
        assertEquals(listOf(1, 55, 100), device.calls.map { it.substringAfter("q=").toInt() })
        assertTrue(true.also { assertTrue(it) })
    }
}
