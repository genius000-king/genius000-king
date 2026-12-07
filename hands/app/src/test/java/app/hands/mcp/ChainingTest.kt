package app.hands.mcp

import app.hands.device.SettleContext
import app.hands.device.SettleMode
import app.hands.device.UiElement
import kotlinx.coroutines.test.runTest
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.jsonObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class ChainingTest {
    private val device = FakeDevice()
    private val reg = ToolRegistry(device)
    private suspend fun call(name: String, json: String) = reg.call(name, JsonRpc.json.parseToJsonElement(json) as JsonObject)
    private fun el(text: String, x: Int = 10, y: Int = 20, flags: String = "click") = UiElement(0, "Button", text, "", "", intArrayOf(x - 5, y - 5, x + 5, y + 5), x, y, flags)

    // ---- the calculator example: ONE call, no fixed sleeps
    @Test fun calculatorSequenceRunsBackToBackWithoutAnySleep() = runTest {
        device.elements = listOf("1", "2", "×", "3", "=", "36").mapIndexed { i, t -> el(t, 10 * (i + 1), 100) }
        device.appearAt["36"] = 0
        val r = call(
            "batch",
            """{"actions":[
              {"tool":"open_app","args":{"name":"calculator"}},
              {"tool":"tap_element","args":{"query":"1"}},{"tool":"tap_element","args":{"query":"2"}},
              {"tool":"tap_element","args":{"query":"×"}},{"tool":"tap_element","args":{"query":"3"}},
              {"tool":"tap_element","args":{"query":"="}},
              {"tool":"wait_for","args":{"text":"36"}}]}""",
        )
        assertFalse(r.firstText, r.isError)
        assertTrue("no fixed sleeps expected, got ${device.sleeps}", device.sleeps.isEmpty())
        assertEquals(5, device.tapTimes.size)
        assertTrue(device.tapTimes.all { it == 0L }) // all at the same virtual instant: nothing waited
        assertTrue(r.firstText!!.contains("7. wait_for OK"))
    }

    @Test fun settleBetweenBatchStepsIsNoneBeforeElementTargetedStepsAndShortAutoOtherwise() = runTest {
        device.elements = listOf(el("A"))
        call("batch", """{"actions":[{"tool":"tap_element","args":{"query":"A"}},{"tool":"tap_element","args":{"query":"A"}},{"tool":"tap","args":{"x":1,"y":2}},{"tool":"tap","args":{"x":3,"y":4}}]}""")
        val modes = device.settles.map { it?.mode }
        assertEquals(listOf(SettleMode.None, SettleMode.Auto, SettleMode.Auto, SettleMode.Auto), modes)
        val last = device.settles.last()!!
        assertEquals(80L, last.quietMs); assertEquals(800L, last.maxMs)
    }

    @Test fun planner() {
        fun st(vararg n: String) = n.map { it to JsonObject(emptyMap()) }
        val s = st("tap", "tap_element", "type_into", "wait_for", "swipe")
        assertEquals(listOf(SettleMode.None, SettleMode.None, SettleMode.None, SettleMode.Auto, SettleMode.Auto), s.indices.map { BatchPlanner.settleFor(s, it).mode })
    }

    // ---- wait_for
    @Test fun waitForReturnsTheMomentTheTextAppears() = runTest {
        device.elements = listOf(el("Done"))
        device.appearAt["Done"] = 300
        val r = call("wait_for", """{"text":"Done"}""")
        assertFalse(r.firstText, r.isError)
        assertTrue("polls must be <= 40 ms: ${device.sleeps}", device.sleeps.all { it <= 40 })
        assertTrue(device.now in 300..340)
    }

    @Test fun waitForTimesOutWithAReadableError() = runTest {
        val r = call("wait_for", """{"text":"never","timeout_ms":200}""")
        assertTrue(r.isError)
        assertTrue(r.firstText!!.contains("Timed out after 200"))
        assertTrue(device.now in 200..240)
    }

    @Test fun waitForGoneAndPackage() = runTest {
        device.elements = listOf(el("Loading"))
        device.goneAt["Loading"] = 120
        assertFalse(call("wait_for", """{"text":"Loading","gone":true}""").isError)
        assertTrue(device.now in 120..160)
        device.fgPkg = "com.a"
        assertFalse(call("wait_for", """{"package":"com.a"}""").isError)
        assertTrue(call("wait_for", """{"package":"com.b","timeout_ms":50}""").isError)
    }

    @Test fun waitForRequiresACondition() = runTest {
        assertTrue(call("wait_for", """{}""").isError)
    }

    // ---- tap_element auto-wait
    @Test fun tapElementWaitsThenTapsImmediately() = runTest {
        device.elements = listOf(el("Send", 7, 9))
        device.appearAt["Send"] = 200
        val r = call("tap_element", """{"query":"Send"}""")
        assertFalse(r.firstText, r.isError)
        assertEquals(1, device.tapTimes.size)
        assertTrue(device.tapTimes[0] in 200..240)
        assertTrue(device.calls.contains("tap 7.0,9.0"))
    }

    @Test fun tapElementTimesOut() = runTest {
        val r = call("tap_element", """{"query":"Nope","timeout_ms":100}""")
        assertTrue(r.isError)
        assertTrue(r.firstText!!.contains("No visible element matches \"Nope\""))
        assertTrue(device.now in 100..140)
        assertTrue(device.tapTimes.isEmpty())
    }

    // ---- type_into
    @Test fun typeIntoWaitsForFieldTapsThenTypesAndRetriesUntilFocused() = runTest {
        device.elements = listOf(el("Search", 50, 60, "edit,click"))
        device.appearAt["Search"] = 80
        device.typeFailsUntil = 160
        val r = call("type_into", """{"query":"Search","text":"hello","submit":true}""")
        assertFalse(r.firstText, r.isError)
        assertTrue(device.calls.contains("tap 50.0,60.0"))
        assertTrue(device.calls.contains("type hello clear=false submit=true"))
        assertTrue(device.sleeps.all { it <= 40 })
        assertEquals(SettleMode.None, device.settles.first()!!.mode) // the focusing tap does not settle
    }

    @Test fun typeIntoPrefersEditableMatch() = runTest {
        device.elements = listOf(el("Name label", 1, 1, "click"), el("Name", 2, 2, "edit"))
        call("type_into", """{"query":"Name","text":"x"}""")
        assertTrue(device.calls.contains("tap 2.0,2.0"))
    }

    @Test fun typeIntoGivesUpWithTheDeviceError() = runTest {
        device.elements = listOf(el("F", 1, 1, "edit"))
        device.typeFailsUntil = Long.MAX_VALUE
        val r = call("type_into", """{"query":"F","text":"x","timeout_ms":150}""")
        assertTrue(r.isError)
        assertTrue(r.firstText!!.contains("No text field is focused"))
    }

    @Test fun newToolsAllowedInBatch() {
        for (t in listOf("wait_for", "type_into", "tap_element", "open_app")) assertTrue(t, t in ToolRegistry.BATCH_TOOLS)
        for (n in listOf("wait_for", "type_into")) assertTrue(reg.find(n)!!.schema["properties"]!!.jsonObject.containsKey("timeout_ms"))
    }
}
