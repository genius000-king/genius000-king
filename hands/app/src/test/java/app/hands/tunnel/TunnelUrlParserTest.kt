package app.hands.tunnel

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class TunnelUrlParserTest {
    @Test fun localhostRunBanner() {
        val out = """
            ===============================================================================
            Welcome to localhost.run!

            Follow @localhost_run on Twitter for updates.
            Create a free account to get a stable URL: https://admin.localhost.run/

            ===============================================================================

            a1b2c3d4e5f6a7.lhr.life tunneled with tls termination, https://a1b2c3d4e5f6a7.lhr.life
            create an account and add your key for a longer lasting domain name.  see https://localhost.run/docs/forever-free/ for more information.
        """.trimIndent()
        assertEquals("https://a1b2c3d4e5f6a7.lhr.life", TunnelUrlParser.parse(out))
    }

    @Test fun pinggyBanner() {
        val out = "You are not authenticated.\r\nYour tunnel will expire in 60 minutes. Upgrade to Pinggy Pro to get unrestricted tunnels. https://dashboard.pinggy.io\r\n\r\nhttp://rnfxd-1-2-3-4.a.free.pinggy.link\r\nhttps://rnfxd-1-2-3-4.a.free.pinggy.link\r\n"
        assertEquals("https://rnfxd-1-2-3-4.a.free.pinggy.link", TunnelUrlParser.parse(out))
    }

    @Test fun ansiCodesAreStripped() {
        assertEquals("https://abc.lhr.life", TunnelUrlParser.parse("\u001B[1;32mhttps://abc.lhr.life\u001B[0m/path?x=1"))
    }

    @Test fun ignoresAdminAndDocsLinks() {
        assertNull(TunnelUrlParser.parse("see https://admin.localhost.run/ and https://localhost.run/docs/ and https://pinggy.io"))
    }

    @Test fun partialOutputYieldsNothingYet() {
        assertNull(TunnelUrlParser.parse("Welcome to localhost.run!\nconnecting"))
        assertNull(TunnelUrlParser.parse(""))
    }

    @Test fun backoffSequence() {
        assertEquals(listOf(2L, 4L, 8L, 16L, 32L, 60L, 60L), (1..7).map { Backoff.delayMs(it) / 1000 })
        assertEquals(60_000L, Backoff.delayMs(500))
    }
}
