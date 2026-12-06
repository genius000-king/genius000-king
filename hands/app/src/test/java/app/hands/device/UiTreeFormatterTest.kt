package app.hands.device

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class UiTreeFormatterTest {
    private val n = UiNodeData(3, 1, "Button", "Send \"it\"", "", "send_btn", 100, 200, 300, 260, listOf("click", "focus"), "com.app")

    @Test fun outlineLine() {
        val s = UiTreeFormatter.outline(listOf(n), false, "NOTE")
        assertTrue(s.lines()[1] == "# com.app")
        assertEquals("  [3] Button \"Send \\\"it\\\"\" id=send_btn c=200,230 b=100,200,300,260 click,focus", s.lines()[2])
    }

    @Test fun truncationAndEmpty() {
        assertTrue(UiTreeFormatter.outline(listOf(n), true, "N").contains("truncated"))
        assertTrue(UiTreeFormatter.outline(emptyList(), false, "N").contains("no visible"))
    }

    @Test fun jsonShape() {
        val j = UiTreeFormatter.json(listOf(n), false, "N")
        assertTrue(j.contains("\"c\":[200,230]"))
        assertTrue(j.contains("\"i\":3"))
        assertEquals(230, n.toElement().cy)
    }
}
