package app.hands.mcp

import app.hands.core.Links
import app.hands.core.log.EventLog
import app.hands.core.util.Net
import app.hands.core.util.Token
import kotlinx.serialization.json.buildJsonObject
import kotlinx.serialization.json.put
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class SmallUnitsTest {
    @Test fun tokenShapeAndUniqueness() {
        val a = Token.generate(); val b = Token.generate()
        assertEquals(43, a.length)
        assertTrue(a.matches(Regex("[A-Za-z0-9_-]+")))
        assertNotEquals(a, b)
    }

    @Test fun tokenMatching() {
        val t = Token.generate()
        assertTrue(Token.matches(t, t))
        assertFalse(Token.matches(t, t + "x"))
        assertFalse(Token.matches(t, t.dropLast(1)))
        assertFalse(Token.matches(t, null))
        assertFalse(Token.matches(t, ""))
        assertFalse(Token.matches("", ""))
    }

    @Test fun limiterBlocksAfterTenFailuresInWindow() {
        var now = 0L
        val l = FailureLimiter({ now })
        repeat(9) { l.recordFailure("1.2.3.4"); now += 1000 }
        assertFalse(l.isBlocked("1.2.3.4"))
        l.recordFailure("1.2.3.4")
        assertTrue(l.isBlocked("1.2.3.4"))
        assertFalse(l.isBlocked("5.6.7.8"))
        now += 299_000
        assertTrue(l.isBlocked("1.2.3.4"))
        now += 2_000
        assertFalse(l.isBlocked("1.2.3.4"))
    }

    @Test fun limiterWindowSlides() {
        var now = 0L
        val l = FailureLimiter({ now })
        repeat(9) { l.recordFailure("ip"); now += 10_000 } // spread over 90 s: never 10 inside 60 s
        l.recordFailure("ip")
        assertFalse(l.isBlocked("ip"))
    }

    @Test fun argSummary() {
        val s = ArgSummary.summarize(buildJsonObject { put("x", 1); put("text", "hello"); put("screenshot_after", true) })
        assertEquals("x=1 text=\"hello\"", s)
    }

    @Test fun eventLogRingAndThumbs() {
        val log = EventLog(capacity = 30)
        repeat(40) { log.add("t$it", "", 1, true, thumbnail = byteArrayOf(1)) }
        assertEquals(30, log.events.value.size)
        assertEquals("t39", log.events.value.first().tool)
        assertEquals(EventLog.MAX_THUMBS, log.events.value.count { it.thumbnail != null })
        assertEquals(40, log.actionCount.value)
    }

    @Test fun clientsInLastMinute() {
        var now = 0L
        val log = EventLog({ now })
        log.noteRequest(); now += 30_000; log.noteRequest(); now += 40_000
        assertEquals(1, log.requestsInLast(60_000))
    }

    @Test fun lanIpPicking() {
        assertEquals("192.168.1.5", Net.pickLanIp(listOf("rmnet0" to "10.1.1.1", "wlan0" to "192.168.1.5")))
        assertEquals("192.168.43.1", Net.pickLanIp(listOf("ap0" to "192.168.43.1")))
        assertNull(Net.pickLanIp(listOf("rmnet_data0" to "100.64.1.2", "lo" to "127.0.0.1")))
        assertTrue(Net.isPrivate("172.20.1.1")); assertFalse(Net.isPrivate("172.32.0.1")); assertFalse(Net.isPrivate("8.8.8.8"))
    }

    @Test fun links() {
        assertEquals("http://192.168.1.5:8765/mcp/abc", Links.local("192.168.1.5", 8765, "abc"))
        assertNull(Links.local(null, 8765, "abc"))
        assertEquals("https://x.lhr.life/mcp/abc", Links.remote("https://x.lhr.life/", "abc"))
        assertEquals("claude mcp add --transport http hands U", Links.claudeCode("U"))
        assertEquals("""{"mcpServers":{"hands":{"type":"http","url":"U"}}}""", Links.json("U"))
        assertEquals("http://h/mcp/••••••", Links.mask("http://h/mcp/secret"))
    }
}
