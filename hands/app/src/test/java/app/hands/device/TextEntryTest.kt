package app.hands.device

import kotlinx.coroutines.test.runTest
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Assert.fail
import org.junit.Test

class TextEntryTest {
    /** Simulated field: [truncateAt] mimics rich editors (Samsung Notes) that keep only a prefix after SET_TEXT. */
    private class FakeField(
        var text: String = "",
        val truncateAt: Int? = null,
        val setRefused: Boolean = false,
        val pasteRefused: Boolean = false,
        override val isPassword: Boolean = false,
        val maskPassword: Boolean = false,
    ) : FieldOps {
        val pastes = mutableListOf<String>()
        var sets = 0
        override suspend fun currentText() = if (maskPassword) "•".repeat(text.length) else text
        override suspend fun setText(s: String): Boolean {
            sets++
            if (setRefused) return false
            text = if (truncateAt != null && s.length > truncateAt) s.take(truncateAt) else s
            return true
        }
        override suspend fun moveCursorToEnd() {}
        override suspend fun paste(s: String): Boolean {
            if (pasteRefused) return false
            pastes += s; text += s; return true
        }
    }

    @Test fun setTextSucceedsAndIsVerified() = runTest {
        val f = FakeField()
        val r = TextEntry.enter(f, "Hello, there", clear = false)
        assertEquals("set_text", r.method); assertTrue(r.verified)
        assertEquals("Hello, there", f.text)
        assertTrue(f.pastes.isEmpty())
    }

    @Test fun truncatedSetTextFallsBackToPasteAndRestores() = runTest {
        val f = FakeField(truncateAt = 9)
        val r = TextEntry.enter(f, "Hello, there, friend", clear = false)
        assertEquals("paste", r.method); assertTrue(r.verified)
        assertEquals("Hello, there, friend", f.text)
    }

    @Test fun appendKeepsExistingTextWhenFallingBack() = runTest {
        val f = FakeField(text = "Note: ", truncateAt = 9)
        val r = TextEntry.enter(f, "Hello world", clear = false)
        assertEquals("paste", r.method)
        assertEquals("Note: Hello world", f.text)
    }

    @Test fun clearReplacesExisting() = runTest {
        val f = FakeField(text = "old stuff")
        TextEntry.enter(f, "new", clear = true)
        assertEquals("new", f.text)
        val g = FakeField(text = "old stuff", truncateAt = 2)
        TextEntry.enter(g, "new text", clear = true)
        assertEquals("new text", g.text)
    }

    @Test fun refusedSetTextUsesPaste() = runTest {
        val f = FakeField(setRefused = true)
        val r = TextEntry.enter(f, "abc", clear = false)
        assertEquals("paste", r.method); assertTrue(r.verified)
    }

    @Test fun longTextIsPastedInChunksOf500() = runTest {
        val long = "x".repeat(1200)
        val f = FakeField(setRefused = true)
        TextEntry.enter(f, long, clear = false)
        assertEquals(listOf(500, 500, 200), f.pastes.map { it.length })
        assertEquals(long, f.text)
    }

    @Test fun unverifiableResultIsReportedNotHidden() = runTest {
        val f = FakeField(truncateAt = 3, pasteRefused = false)
        // paste works in this fake, so make paste also truncate by refusing verification: simulate editor swallowing paste
        val swallow = object : FieldOps by f {
            override suspend fun paste(s: String): Boolean = true // reports success but nothing inserted
        }
        val r = TextEntry.enter(swallow, "Hello world", clear = false)
        assertFalse(r.verified)
        assertTrue(r.note!!.contains("could not be verified"))
    }

    @Test fun bothRefusedThrows() = runTest {
        try { TextEntry.enter(FakeField(setRefused = true, pasteRefused = true), "abc", clear = false); fail() }
        catch (e: DeviceException) { assertTrue(e.message!!.contains("rejected")) }
    }

    @Test fun passwordFieldsAreVerifiedByLength() = runTest {
        val f = FakeField(isPassword = true, maskPassword = true)
        val r = TextEntry.enter(f, "s3cret!", clear = true)
        assertEquals("set_text", r.method); assertTrue(r.verified)
    }

    @Test fun lineBreakNormalisationDoesNotCauseFalseFailure() = runTest {
        val f = object : FieldOps by FakeField() {
            var t = ""
            override suspend fun currentText() = t
            override suspend fun setText(s: String): Boolean { t = s.replace("\n", "\r\n"); return true }
        }
        val r = TextEntry.enter(f, "a\nb", clear = true)
        assertEquals("set_text", r.method)
    }
}
