package app.hands.mcp

import org.junit.Assert.assertEquals
import org.junit.Test

class ClientIpTest {
    @Test fun lanClientIgnoresForwardedHeader() = assertEquals("192.168.1.5", ClientIp.resolve("192.168.1.5", "9.9.9.9"))
    @Test fun loopbackUsesLastEntryNotClientSupplied() =
        assertEquals("203.0.113.7", ClientIp.resolve("127.0.0.1", "1.2.3.4, 203.0.113.7"))
    @Test fun loopbackWithoutHeaderFallsBack() = assertEquals("127.0.0.1", ClientIp.resolve("127.0.0.1", null))
    @Test fun blankEntriesSkipped() = assertEquals("127.0.0.1", ClientIp.resolve("127.0.0.1", " , "))
}
