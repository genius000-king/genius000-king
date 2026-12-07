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

    private fun node(i: Int, text: String, desc: String = "", extra: String = "", l: Int = 0, t: Int = 0) =
        UiNodeData(i, 0, "View", text, desc, "", l, t, l + 100, t + 40, emptyList(), "p", extra)

    @Test fun textOnlyListsTextsWithCentersAndCollapsesDuplicates() {
        val s = UiTreeFormatter.textOnly(
            listOf(node(0, "Milk 1L", l = 0, t = 0), node(1, "Milk 1L", l = 0, t = 0), node(2, "", desc = "Add to cart", l = 200, t = 100), node(3, "", extra = "Search", l = 0, t = 300), node(4, "")),
            false, "NOTE",
        )
        assertEquals(listOf("NOTE", "\"Milk 1L\" c=50,20", "\"Add to cart\" c=250,120", "\"Search\" c=50,320"), s.lines())
    }

    @Test fun textOnlyEmptyAndTruncated() {
        assertTrue(UiTreeFormatter.textOnly(emptyList(), false, "N").contains("no visible text"))
        val s = UiTreeFormatter.textOnly(listOf(node(0, "a")), true, "N", 7)
        assertTrue(s.contains("truncated at 7"))
    }

    @Test fun hintIsShownInOutlineAndJson() {
        val n2 = node(0, "", extra = "Type here")
        assertTrue(UiTreeFormatter.outline(listOf(n2), false, "N").contains("hint=\"Type here\""))
        assertTrue(UiTreeFormatter.json(listOf(n2), false, "N").contains("\"hint\":\"Type here\""))
    }
}
