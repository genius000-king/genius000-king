package com.genius.appguard.domain

import com.genius.appguard.domain.geometry.IntRect
import com.genius.appguard.domain.matching.NodeSnapshot
import com.genius.appguard.domain.matching.PickerHitTest
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Test

class PickerHitTestTest {
    private val root = NodeSnapshot(IntRect(0, 0, 1080, 2400), null, "FrameLayout", null, null, clickable = false)
    private val toolbar = NodeSnapshot(IntRect(0, 0, 1080, 200), "app:id/toolbar", "ViewGroup", null, null, clickable = false)
    private val button = NodeSnapshot(IntRect(900, 40, 1060, 160), "app:id/call", "FrameLayout", null, "Call", clickable = true)
    private val icon = NodeSnapshot(IntRect(940, 60, 1020, 140), null, "ImageView", null, null, clickable = false)
    private val screenArea = 1080L * 2400

    @Test fun `tap on an icon selects the clickable button that contains it`() {
        val r = PickerHitTest.hit(listOf(root, toolbar, button, icon), 980, 100, screenArea)!!
        assertEquals(button, r.selected)
    }

    @Test fun `user can walk up and down the chain`() {
        val r = PickerHitTest.hit(listOf(root, toolbar, button, icon), 980, 100, screenArea)!!
        assertEquals(toolbar, r.grow().selected)
        assertFalse(r.grow().canGrow()) // root covers the whole screen and is excluded
        // The bare icon has no id, label or click handler: shielding only it would leave the button tappable.
        assertFalse(r.canShrink())
        assertEquals(button, r.grow().shrink().selected)
    }

    @Test fun `tap on empty space returns null`() {
        assertNull(PickerHitTest.hit(listOf(root, toolbar), 500, 1500, screenArea))
    }
}
