package app.hands.mcp

import app.hands.device.CallTiming
import app.hands.device.CaptureThrottle
import app.hands.device.SettleContext
import app.hands.device.awaitCondition
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.test.currentTime
import kotlinx.coroutines.test.runTest
import kotlinx.serialization.json.JsonObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

@OptIn(ExperimentalCoroutinesApi::class)
class FastLoopTest {
    private val device = FakeDevice()
    private val reg = ToolRegistry(device)
    private suspend fun call(name: String, json: String) = reg.call(name, JsonRpc.json.parseToJsonElement(json) as JsonObject)

    @Test fun settleDefaultsAreFast() {
        assertEquals(120L, SettleContext.DEFAULT_QUIET_MS)
        assertEquals(1000L, SettleContext.DEFAULT_MAX_MS)
        assertEquals(100L, SettleContext.BATCH_QUIET_MS)
    }

    // ---- observe_after
    @Test fun observeNoneAddsNothing() = runTest {
        val r = call("tap", """{"x":1,"y":2}""")
        assertNull(r.firstImage)
        assertTrue(device.calls.none { it.startsWith("screenshot") || it.startsWith("tree") })
    }

    @Test fun observeScreenshotUsesFastSettingsAndKeepsCoordinateSpace() = runTest {
        val r = call("tap", """{"x":1,"y":2,"observe_after":"screenshot"}""")
        assertNotNull(r.firstImage)
        val shot = device.calls.single { it.startsWith("screenshot") }
        assertTrue(shot, shot.contains("max=null") && shot.endsWith("q=70"))
    }

    @Test fun screenshotAfterIsAnAliasForObserveScreenshot() = runTest {
        val r = call("tap", """{"x":1,"y":2,"screenshot_after":true}""")
        assertNotNull(r.firstImage)
        assertTrue(device.calls.single { it.startsWith("screenshot") }.endsWith("q=70"))
    }

    @Test fun observeUiUsesTextOnlyTreeNoScreenshot() = runTest {
        val r = call("tap", """{"x":1,"y":2,"observe_after":"ui"}""")
        assertNull(r.firstImage)
        assertTrue(device.calls.any { it.startsWith("tree text_only") })
        assertTrue(device.calls.none { it.startsWith("screenshot") })
        assertTrue(r.content.any { it is Content.Text && it.text.startsWith("UI after") })
    }

    @Test fun observeBothAndInvalid() = runTest {
        val r = call("tap", """{"x":1,"y":2,"observe_after":"both"}""")
        assertNotNull(r.firstImage)
        assertTrue(device.calls.any { it.startsWith("tree text_only") })
        assertTrue(call("tap", """{"x":1,"y":2,"observe_after":"sometimes"}""").isError)
    }

    @Test fun batchObservesOnceAtTheEnd() = runTest {
        call("batch", """{"actions":[{"tool":"tap","args":{"x":1,"y":2,"observe_after":"both"}},{"tool":"tap","args":{"x":3,"y":4}}],"observe_after":"ui"}""")
        assertEquals(1, device.calls.count { it.startsWith("tree") })
        assertEquals(0, device.calls.count { it.startsWith("screenshot") })
    }

    @Test fun observeIsNotAppliedWhenTheActionFailed() = runTest {
        device.failTap = "no"
        call("tap", """{"x":1,"y":2,"observe_after":"both"}""")
        assertTrue(device.calls.none { it.startsWith("screenshot") || it.startsWith("tree") })
    }

    @Test fun schemaListsObserveAfterOnActionsAndBatch() {
        for (n in listOf("tap", "swipe", "type_text", "draw", "batch", "open_app")) {
            val p = reg.find(n)!!.schema["properties"] as JsonObject
            assertTrue(n, p.containsKey("observe_after"))
        }
    }

    // ---- timing line
    @Test fun everyResultEndsWithTimingLine() = runTest {
        for (r in listOf(call("tap", """{"x":1,"y":2}"""), call("screenshot", "{}"), call("tap", """{"x":1}"""), call("device_info", "{}"))) {
            val last = r.content.filterIsInstance<Content.Text>().last().text.lines().last()
            assertTrue(last, Regex("""⏱ \d+ ms.*""").matches(last))
        }
    }

    @Test fun timingBreakdownFormat() {
        val t = CallTiming(); t.gestureMs = 70; t.settleMs = 180; t.encodeMs = 35
        assertEquals("⏱ 412 ms (gesture 70, settle 180, encode 35)", t.format(412))
        assertEquals("⏱ 9 ms", CallTiming().format(9))
    }

    // ---- open_app then
    @Test fun openAppRunsThenSteps() = runTest {
        val r = call("open_app", """{"name":"calc","then":[{"tool":"tap","args":{"x":1,"y":2}},{"tool":"press_key","args":{"key":"back"}}]}""")
        assertFalse(r.isError)
        assertEquals(listOf("open calc", "tap 1.0,2.0", "key back"), device.calls)
        val t = r.firstText!!
        assertTrue(t.contains("1. tap OK")); assertTrue(t.contains("2. press_key OK"))
        assertTrue(t.startsWith("Launched calc"))
    }

    @Test fun openAppThenIsValidatedBeforeLaunching() = runTest {
        val r = call("open_app", """{"name":"calc","then":[{"tool":"screenshot","args":{}}]}""")
        assertTrue(r.isError)
        assertTrue(device.calls.isEmpty())
    }

    // ---- screenshot throttle
    @Test fun throttleWaitsOnlyTheRemainder() {
        val t = CaptureThrottle(350)
        assertEquals(0L, t.waitMs(1000))
        t.mark(1000)
        assertEquals(350L, t.waitMs(1000))
        assertEquals(100L, t.waitMs(1250))
        assertEquals(0L, t.waitMs(1400))
    }

    @Test fun throttleLearnsTheSlowerIntervalAfterAnIntervalError() {
        val t = CaptureThrottle(350)
        t.mark(0)
        t.intervalTooShort(500)
        assertEquals(1050L, t.minIntervalMs)
        assertEquals(1050L, t.waitMs(500))
        t.mark(500)
        assertEquals(1050L, t.waitMs(500))
    }

    // ---- wait for foreground
    @Test fun awaitConditionReturnsAsSoonAsTrue() = runTest {
        var n = 0
        val ok = awaitCondition(4000, 50, { testScheduler.currentTime }) { ++n >= 3 }
        assertTrue(ok)
        assertEquals(100L, currentTime)
    }

    @Test fun awaitConditionTimesOut() = runTest {
        assertFalse(awaitCondition(500, 100, { testScheduler.currentTime }) { false })
        assertTrue(currentTime in 500..700)
    }
}
