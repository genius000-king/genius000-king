package app.hands.device

import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class ImeIdsTest {
    @Test fun shortAndLongComponentFormsMatch() {
        assertTrue(ImeIds.same("app.hands/.device.HandsKeyboard", "app.hands/app.hands.device.HandsKeyboard"))
        assertTrue(ImeIds.same("app.hands/app.hands.device.HandsKeyboard", "app.hands/.device.HandsKeyboard"))
        assertFalse(ImeIds.same("app.hands/.device.HandsKeyboard", "com.google.android.inputmethod.latin/com.android.inputmethod.latin.LatinIME"))
        assertFalse(ImeIds.same(null, "app.hands/.device.HandsKeyboard"))
        assertFalse(ImeIds.same("", ""))
    }

    @Test fun enabledListIsColonSeparated() {
        val list = "com.google.android.inputmethod.latin/com.android.inputmethod.latin.LatinIME:app.hands/.device.HandsKeyboard"
        assertTrue(ImeIds.containsEnabled(list, "app.hands/app.hands.device.HandsKeyboard"))
        assertFalse(ImeIds.containsEnabled("com.google.android.inputmethod.latin/x.Y", "app.hands/.device.HandsKeyboard"))
        assertFalse(ImeIds.containsEnabled(null, "app.hands/.device.HandsKeyboard"))
    }
}
