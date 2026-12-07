package app.hands.device

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class ForegroundResolverTest {
    private fun w(pkg: String?, type: Int = ForegroundResolver.TYPE_APPLICATION, layer: Int = 0, active: Boolean = false, focused: Boolean = false) =
        WinInfo(type, layer, active, focused, pkg)

    @Test fun focusedApplicationWindowWins() {
        val r = ForegroundResolver.resolve(listOf(w("com.sec.android.app.launcher", layer = 1, active = true), w("com.samsung.android.app.notes", layer = 0, focused = true)), null)
        assertEquals("com.samsung.android.app.notes", r)
    }

    @Test fun activeIsUsedWhenNothingIsFocused() {
        assertEquals("a", ForegroundResolver.resolve(listOf(w("b", layer = 5), w("a", layer = 1, active = true)), null))
    }

    @Test fun highestLayerIsTheLastResortAmongApplicationWindows() {
        assertEquals("b", ForegroundResolver.resolve(listOf(w("a", layer = 1), w("b", layer = 3)), null))
    }

    @Test fun systemUiOverlaysAndEdgePanelsAreIgnored() {
        val wins = listOf(
            w("com.android.systemui", layer = 9, focused = true),
            w("com.samsung.android.app.cocktailbarservice", layer = 8, active = true),
            w("com.samsung.android.app.notes", layer = 1),
        )
        assertEquals("com.samsung.android.app.notes", ForegroundResolver.resolve(wins, null))
    }

    @Test fun nonApplicationWindowsAreIgnored() {
        val wins = listOf(w("com.google.android.inputmethod.latin", type = 2, focused = true), w("x", layer = 0))
        assertEquals("x", ForegroundResolver.resolve(wins, null))
    }

    @Test fun windowsWithoutRootFallBackToTheLastWindowStateEvent() {
        assertEquals("com.samsung.android.app.notes", ForegroundResolver.resolve(listOf(w(null, focused = true)), "com.samsung.android.app.notes"))
        assertEquals("com.samsung.android.app.notes", ForegroundResolver.resolve(emptyList(), "com.samsung.android.app.notes"))
    }

    @Test fun ignoredFallbackAndUnknown() {
        assertNull(ForegroundResolver.resolve(emptyList(), "com.android.systemui"))
        assertNull(ForegroundResolver.resolve(emptyList(), null))
    }
}
