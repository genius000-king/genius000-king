package com.genius.appguard.domain

import com.genius.appguard.domain.geometry.IntRect
import com.genius.appguard.domain.matching.NodeMatcher
import com.genius.appguard.domain.matching.NodeSnapshot
import com.genius.appguard.domain.model.NodeSignature
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class NodeMatcherTest {
    private val w = 1080
    private val h = 2400

    private fun node(
        l: Int, t: Int, r: Int, b: Int,
        id: String? = null, text: String? = null, desc: String? = null,
        cls: String = "android.widget.ImageButton", path: List<Int> = emptyList(),
    ) = NodeSnapshot(IntRect(l, t, r, b), id, cls, text, desc, clickable = true, indexPath = path)

    @Test fun `finds element by resource id after it moved and the screen size changed`() {
        // Captured on a 1080x2400 phone at the bottom right…
        val captured = node(950, 2200, 1060, 2300, id = "com.whatsapp:id/voice_note_btn")
        val sig = NodeMatcher.signatureOf(captured, w, h)
        // …found on a tablet in landscape somewhere else entirely.
        val now = listOf(
            node(0, 0, 2560, 1600, cls = "android.widget.FrameLayout"),
            node(2400, 1450, 2540, 1580, id = "com.whatsapp:id/voice_note_btn"),
            node(2250, 1450, 2390, 1580, id = "com.whatsapp:id/camera_btn"),
        )
        val m = NodeMatcher.match(sig, now, 2560, 1600, matchAll = false)
        assertEquals(1, m.size)
        assertEquals(IntRect(2400, 1450, 2540, 1580), m.single().bounds)
    }

    @Test fun `missing element yields no match`() {
        val sig = NodeSignature(viewId = "app:id/gone")
        assertTrue(NodeMatcher.match(sig, listOf(node(0, 0, 10, 10, id = "app:id/other")), w, h, false).isEmpty())
    }

    @Test fun `label match when there is no id`() {
        val sig = NodeSignature(contentDescription = "Video call", className = "android.widget.ImageButton")
        val nodes = listOf(node(0, 0, 10, 10, desc = "Voice call"), node(20, 0, 30, 10, desc = "Video call"))
        assertEquals("Video call", NodeMatcher.match(sig, nodes, w, h, false).single().contentDescription)
    }

    @Test fun `same label reused - prefers same widget class`() {
        val sig = NodeSignature(text = "Call", className = "android.widget.Button")
        val nodes = listOf(
            node(0, 0, 100, 40, text = "Call", cls = "android.widget.TextView"),
            node(0, 100, 100, 140, text = "Call", cls = "android.widget.Button"),
        )
        assertEquals("android.widget.Button", NodeMatcher.match(sig, nodes, w, h, false).single().className)
    }

    @Test fun `list rows sharing an id - single mode picks the row with the same text`() {
        val sig = NodeSignature(viewId = "app:id/row", text = "Ahmed", indexPath = listOf(0, 3))
        val rows = listOf(
            node(0, 100, 1080, 200, id = "app:id/row", text = "Sara", path = listOf(0, 1)),
            node(0, 200, 1080, 300, id = "app:id/row", text = "Ahmed", path = listOf(0, 2)),
            node(0, 300, 1080, 400, id = "app:id/row", text = "Omar", path = listOf(0, 3)),
        )
        assertEquals("Ahmed", NodeMatcher.match(sig, rows, w, h, false).single().text)
        assertEquals(3, NodeMatcher.match(sig, rows, w, h, matchAll = true).size)
    }

    @Test fun `ties are broken by the position where the element was picked`() {
        val sig = NodeSignature(viewId = "app:id/fab", relativeBounds = NodeMatcher.relative(IntRect(900, 2100, 1000, 2200), w, h))
        val nodes = listOf(node(50, 100, 150, 200, id = "app:id/fab"), node(910, 2090, 1010, 2190, id = "app:id/fab"))
        assertEquals(910, NodeMatcher.match(sig, nodes, w, h, false).single().bounds.left)
    }

    @Test fun `structural path is the last resort`() {
        val sig = NodeSignature(className = "android.view.View", indexPath = listOf(0, 2, 1))
        val nodes = listOf(
            node(0, 0, 10, 10, cls = "android.view.View", path = listOf(0, 2, 0)),
            node(0, 20, 10, 30, cls = "android.view.View", path = listOf(0, 2, 1)),
        )
        assertEquals(listOf(0, 2, 1), NodeMatcher.match(sig, nodes, w, h, false).single().indexPath)
    }

    @Test fun `empty bounds are never matched`() {
        val sig = NodeSignature(viewId = "app:id/x")
        assertTrue(NodeMatcher.match(sig, listOf(node(5, 5, 5, 5, id = "app:id/x")), w, h, false).isEmpty())
    }

    @Test fun `leak check - same id same row is protected, other row is not`() {
        val sig = NodeSignature(viewId = "app:id/row", text = "Ahmed")
        assertTrue(NodeMatcher.isProtectedElement(sig, node(0, 0, 1, 1, id = "app:id/row", text = "Ahmed"), matchAll = false))
        assertFalse(NodeMatcher.isProtectedElement(sig, node(0, 0, 1, 1, id = "app:id/row", text = "Sara"), matchAll = false))
        assertTrue(NodeMatcher.isProtectedElement(sig, node(0, 0, 1, 1, id = "app:id/row", text = "Sara"), matchAll = true))
    }

    @Test fun `leak check - structure only rules never trigger Back`() {
        val sig = NodeSignature(className = "android.view.View", indexPath = listOf(0, 1))
        assertFalse(NodeMatcher.isProtectedElement(sig, node(0, 0, 1, 1, cls = "android.view.View", path = listOf(0, 1)), matchAll = false))
    }
}
