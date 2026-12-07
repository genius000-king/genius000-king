package app.hands.device

import android.view.KeyEvent
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class ImeKeysTest {
    @Test fun mapsKeyNamesToKeyCodes() {
        assertEquals(KeyEvent.KEYCODE_TAB, ImeKeys.code("tab"))
        assertEquals(KeyEvent.KEYCODE_DEL, ImeKeys.code("backspace"))
        assertEquals(KeyEvent.KEYCODE_FORWARD_DEL, ImeKeys.code("delete"))
        assertEquals(KeyEvent.KEYCODE_DPAD_LEFT, ImeKeys.code("left"))
        assertEquals(KeyEvent.KEYCODE_DPAD_LEFT, ImeKeys.code("arrow_left"))
        assertEquals(KeyEvent.KEYCODE_ESCAPE, ImeKeys.code("escape"))
        assertEquals(KeyEvent.KEYCODE_ENTER, ImeKeys.code("enter"))
        assertNull(ImeKeys.code("home")) // global actions are not IME keys
    }

    @Test fun normalisesSpellings() {
        assertEquals("select_all", ImeKeys.normalize("Select All"))
        assertEquals("up", ImeKeys.normalize("arrow-up"))
        assertTrue(ImeKeys.isImeKey("select_all"))
        assertTrue(ImeKeys.isImeKey("enter"))
        assertTrue(!ImeKeys.isImeKey("home"))
    }
}
