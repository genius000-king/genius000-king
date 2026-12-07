package com.genius.appguard.domain

import com.genius.appguard.domain.geometry.IntRect
import com.genius.appguard.domain.geometry.ShieldGeometry
import com.genius.appguard.domain.geometry.VisibleArea
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class VisibleAreaTest {
    private val screen = IntRect(0, 0, 1080, 2400)

    @Test fun `element fully on screen is unchanged`() {
        val e = IntRect(100, 200, 300, 400)
        assertEquals(e, VisibleArea.compute(e, screen, emptyList()))
    }

    @Test fun `element scrolled partly out of its window is clipped to the window`() {
        val window = IntRect(0, 150, 1080, 2250)
        assertEquals(IntRect(100, 150, 300, 260), VisibleArea.compute(IntRect(100, 80, 300, 260), window, emptyList()))
    }

    @Test fun `element entirely outside the window is hidden`() {
        assertNull(VisibleArea.compute(IntRect(0, 2500, 100, 2600), screen, emptyList()))
    }

    @Test fun `keyboard covering the bottom half leaves only the top part`() {
        val keyboard = IntRect(0, 1500, 1080, 2400)
        val send = IntRect(900, 1400, 1060, 1600)
        assertEquals(IntRect(900, 1400, 1060, 1500), VisibleArea.compute(send, screen, listOf(keyboard)))
    }

    @Test fun `element hidden completely under the notification shade is hidden`() {
        val shade = IntRect(0, 0, 1080, 2400)
        assertNull(VisibleArea.compute(IntRect(10, 10, 50, 50), screen, listOf(shade)))
    }

    @Test fun `hole in the middle keeps the largest remaining slab`() {
        val e = IntRect(0, 0, 100, 100)
        val r = VisibleArea.subtract(e, IntRect(30, 0, 40, 100))!!
        assertEquals(IntRect(40, 0, 100, 100), r)
    }

    @Test fun `non overlapping occluder is ignored`() {
        val e = IntRect(0, 0, 100, 100)
        assertEquals(e, VisibleArea.subtract(e, IntRect(200, 200, 300, 300)))
    }

    @Test fun `shield grows by padding but stays inside the app window`() {
        val window = IntRect(0, 100, 1080, 2300)
        val r = ShieldGeometry.shieldRect(IntRect(0, 110, 100, 200), 20, window)
        assertEquals(IntRect(0, 100, 120, 220), r)
    }

    @Test fun `shield always covers the whole element`() {
        val visible = IntRect(10, 10, 60, 60)
        val r = ShieldGeometry.shieldRect(visible, 8, IntRect(20, 20, 30, 30))
        assertTrue(r.contains(visible))
    }

    @Test fun `scroll cover keeps the old spot and adds the new one`() {
        val list = IntRect(0, 200, 1080, 2000)
        val shield = IntRect(100, 1000, 300, 1100)
        // Content moved up by 150px: cover both 1000..1100 and 850..950.
        assertEquals(IntRect(100, 850, 300, 1100), ShieldGeometry.scrollCover(shield, list, 0, -150))
    }

    @Test fun `scroll cover never shrinks and ignores shields outside the list`() {
        val list = IntRect(0, 200, 1080, 2000)
        val fab = IntRect(900, 2100, 1040, 2240)
        assertEquals(fab, ShieldGeometry.scrollCover(fab, list, 0, -300))
        val nearEdge = IntRect(100, 220, 300, 320)
        val r = ShieldGeometry.scrollCover(nearEdge, list, 0, -400) // moved fully out of the list
        assertTrue(r.contains(nearEdge))
    }
}
