package app.hands.device

import kotlinx.coroutines.test.runTest
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class TextTyperTest {
    private class FakeField(var text: String = "", val setRefused: Boolean = false) : FieldOps {
        val pastes = mutableListOf<String>()
        var sets = 0
        override val isPassword = false
        override suspend fun currentText() = text
        override suspend fun setText(s: String): Boolean { sets++; if (setRefused) return false; text = s; return true }
        override suspend fun moveCursorToEnd() {}
        override suspend fun paste(s: String): Boolean { pastes += s; text += s; return true }
    }

    private class FakeIme(
        var connected: Boolean,
        val enabled: Boolean = true,
        val switchable: Boolean = true,
        val commitOk: Boolean = true,
        val field: FakeField? = null,
        val swallow: Boolean = false, // commit "succeeds" but nothing is readable (canvas editors)
    ) : ImeAccess {
        val commits = mutableListOf<String>()
        val log = mutableListOf<String>()
        override fun hasConnection() = connected
        override fun isEnabled() = enabled
        override fun canSwitch() = switchable
        override suspend fun switchToHands(): Boolean { log += "switch"; connected = true; return true }
        override suspend fun switchBack() { log += "back"; connected = false }
        override suspend fun commit(text: String): Boolean {
            if (!commitOk) return false
            commits += text
            if (!swallow) field?.let { it.text += text }
            return true
        }
        override suspend fun clearAll(): Boolean { log += "clear"; field?.text = ""; return true }
    }

    @Test fun usesTheHandsKeyboardWhenItIsCurrent() = runTest {
        val f = FakeField("ab"); val ime = FakeIme(true, field = f)
        val r = TextTyper.type(ime, f, "Hello", clear = false, keepHands = false)
        assertEquals("hands_keyboard", r.method); assertTrue(r.verified)
        assertEquals(listOf("Hello"), ime.commits)
        assertEquals(0, f.sets); assertTrue(f.pastes.isEmpty())
        assertEquals("abHello", f.text)
        assertTrue(ime.log.isEmpty()) // no switching when it is already current
    }

    @Test fun clearSelectsAllFirst() = runTest {
        val f = FakeField("old"); val ime = FakeIme(true, field = f)
        TextTyper.type(ime, f, "new", clear = true, keepHands = false)
        assertEquals(listOf("clear"), ime.log); assertEquals("new", f.text)
    }

    @Test fun longTextIsCommittedInChunksOf4000() = runTest {
        val f = FakeField(); val ime = FakeIme(true, field = f)
        TextTyper.type(ime, f, "x".repeat(9000), false, false)
        assertEquals(listOf(4000, 4000, 1000), ime.commits.map { it.length })
    }

    @Test fun switchesToHandsThenBackWhenEnabledButNotCurrent() = runTest {
        val f = FakeField(); val ime = FakeIme(false, field = f)
        val r = TextTyper.type(ime, f, "hi", false, keepHands = false)
        assertEquals("hands_keyboard", r.method)
        assertEquals(listOf("switch", "back"), ime.log)
    }

    @Test fun keepHandsKeyboardSkipsSwitchingBack() = runTest {
        val f = FakeField(); val ime = FakeIme(false, field = f)
        TextTyper.type(ime, f, "hi", false, keepHands = true)
        assertEquals(listOf("switch"), ime.log)
    }

    @Test fun notEnabledOrNotSwitchableFallsBackToSetText() = runTest {
        for (ime in listOf(FakeIme(false, enabled = false), FakeIme(false, switchable = false), null)) {
            val f = FakeField()
            val r = TextTyper.type(ime, f, "abc", false, false)
            assertEquals("set_text", r.method); assertEquals("abc", f.text)
            assertTrue(ime?.commits.isNullOrEmpty())
        }
    }

    @Test fun failedCommitFallsBackToSetText() = runTest {
        val f = FakeField(); val ime = FakeIme(true, commitOk = false, field = f)
        val r = TextTyper.type(ime, f, "abc", false, false)
        assertEquals("set_text", r.method); assertEquals("abc", f.text)
    }

    @Test fun commitThatCannotBeReadBackIsReportedUnverifiedAndNeverDuplicated() = runTest {
        val f = FakeField(); val ime = FakeIme(true, field = f, swallow = true)
        val r = TextTyper.type(ime, f, "abc", false, false)
        assertEquals("hands_keyboard", r.method); assertFalse(r.verified)
        assertTrue(r.note!!.contains("read back"))
        assertEquals(1, ime.commits.size); assertEquals(0, f.sets)
    }

    @Test fun clipboardPasteIsLastResortAndSaysSo() = runTest {
        val f = FakeField(setRefused = true)
        val r = TextTyper.type(null, f, "abc", false, false)
        assertEquals("paste", r.method)
        assertTrue(r.note!!.contains("last resort"))
    }
}
