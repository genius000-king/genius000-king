package app.hands.core

import app.hands.ui.Formatters
import org.junit.Assert.assertEquals
import org.junit.Test

class LinksTest {
    @Test fun masksTokenInTheMiddle() = assertEquals(
        "http://192.168.1.23:8765/mcp/k3J9…6MoE",
        Links.maskMiddle("http://192.168.1.23:8765/mcp/k3J9xQ2mVb7LdP0aTnYw4RzUeHs8CfGiOq1XvBt6MoE"),
    )
    @Test fun shortTokenUntouched() = assertEquals("http://h/mcp/abc", Links.maskMiddle("http://h/mcp/abc"))
    @Test fun secondsAreLatinWithOneDecimal() {
        java.util.Locale.setDefault(java.util.Locale("ar", "SA"))
        assertEquals("0.6", Formatters.seconds(612))
        assertEquals("1.2", Formatters.seconds(1184))
        assertEquals("01:02", Formatters.uptime(62_000))
    }
}
