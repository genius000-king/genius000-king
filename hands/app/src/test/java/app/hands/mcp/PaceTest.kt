package app.hands.mcp

import kotlinx.coroutines.test.runTest
import kotlinx.serialization.json.buildJsonArray
import kotlinx.serialization.json.buildJsonObject
import kotlinx.serialization.json.put
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class PaceTest {
    private var now = 0L
    private val slept = ArrayList<Long>()
    private fun gate(gap: Long) = PaceGate({ gap }, { now }) { slept += it; now += it }

    @Test fun firstStepNeverWaits() = runTest {
        val g = gate(250); g.beforeStep()
        assertTrue(slept.isEmpty())
    }

    @Test fun waitsRemainingGapBetweenStarts() = runTest {
        val g = gate(250); g.beforeStep(); now += 100; g.beforeStep()
        assertEquals(listOf(150L), slept)
    }

    @Test fun slowStepAddsNoDelay() = runTest {
        val g = gate(250); g.beforeStep(); now += 400; g.beforeStep()
        assertTrue(slept.isEmpty())
    }

    @Test fun zeroGapIsFastest() = runTest {
        val g = gate(0); g.beforeStep(); g.beforeStep(); g.beforeStep()
        assertTrue(slept.isEmpty())
    }

    @Test fun consecutiveStartsAreSpacedByGap() = runTest {
        val g = gate(250); val starts = ArrayList<Long>()
        repeat(4) { g.beforeStep(); starts += now }
        assertEquals(listOf(0L, 250L, 500L, 750L), starts)
    }
}

class ActivityLabelTest {
    private fun o(vararg p: Pair<String, String>) = buildJsonObject { p.forEach { put(it.first, it.second) } }

    @Test fun english() {
        assertEquals("Tapping", ActivityLabel.of("tap", o(), false))
        assertEquals("Tapping: Search", ActivityLabel.of("tap_element", o("query" to "Search"), false))
        assertEquals("Typing…", ActivityLabel.of("type_into", o(), false))
        assertEquals("Scrolling", ActivityLabel.of("scroll", o(), false))
        assertEquals("Opening Chrome", ActivityLabel.of("open_app", o("name" to "Chrome"), false))
        assertEquals("Looking", ActivityLabel.of("screenshot", o(), false))
        assertEquals("Drawing", ActivityLabel.of("draw", o(), false))
        assertEquals("Reading files", ActivityLabel.of("list_files", o(), false))
        assertEquals("Waiting…", ActivityLabel.of("wait_for", o(), false))
        assertEquals("Pressing key", ActivityLabel.of("press_key", o(), false)); assertEquals("frobnicate", ActivityLabel.of("frobnicate", o(), false))
        val items = buildJsonObject { put("items", buildJsonArray { add(o("from" to "a")); add(o("from" to "b")) }) }
        assertEquals("Moving 2 files", ActivityLabel.of("move_files", items, false))
    }

    @Test fun arabic() {
        assertEquals("يضغط: بحث", ActivityLabel.of("tap_element", o("query" to "بحث"), true))
        assertEquals("يفتح: كروم", ActivityLabel.of("open_app", o("name" to "كروم"), true))
        assertEquals("يكتب…", ActivityLabel.of("type_text", o(), true))
        assertEquals("ينظر للشاشة", ActivityLabel.of("get_ui_tree", o(), true))
        assertEquals("يفكّر…", ActivityLabel.thinking(true))
    }

    @Test fun language() {
        assertTrue(ActivityLabel.isArabic("system", "ar")); assertFalse(ActivityLabel.isArabic("system", "en"))
        assertTrue(ActivityLabel.isArabic("ar", "en")); assertFalse(ActivityLabel.isArabic("en", "ar"))
    }
}

class ReporterTest {
    @Test fun busyPerStepAndIdleOnlyAtOutermostCall() = runTest {
        val ev = ArrayList<String>()
        val rep = object : ActivityReporter {
            override fun busy(label: String) { ev += "b:$label" }
            override fun idle() { ev += "idle" }
            override fun off() {}
        }
        val reg = ToolRegistry(FakeDevice(), reporter = rep)
        reg.call("batch", buildJsonObject {
            put("actions", buildJsonArray { add(buildJsonObject { put("tool", "tap"); put("args", buildJsonObject { put("x", 1); put("y", 2) }) }) })
        })
        assertEquals(listOf("b:Running 1 steps", "b:Tapping", "idle"), ev)
    }
}
