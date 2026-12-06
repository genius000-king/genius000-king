package app.hands.device

import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class QueryMatchTest {
    @Test fun normalFieldMatchesText() = assertTrue(QueryMatch.matches("sen", "Send", null, null, false))
    @Test fun passwordValueCannotBeProbed() = assertFalse(QueryMatch.matches("hunter", "hunter2", "hunter2", null, true))
    @Test fun passwordStillFoundById() = assertTrue(QueryMatch.matches("pass", "x", null, "com.a:id/password", true))
}
