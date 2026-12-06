package app.hands.tunnel

/** Extracts the public https URL from the text a tunnel provider prints on the SSH session. */
object TunnelUrlParser {
    private val ansi = Regex("\u001B\\[[0-9;?]*[ -/]*[@-~]")
    private val url = Regex("https://[A-Za-z0-9][A-Za-z0-9.-]*\\.[A-Za-z]{2,}(?:/[^\\s\"'<>)]*)?")

    private val tunnelSuffixes = listOf(".lhr.life", ".localhost.run", ".pinggy.link", ".pinggy.io", ".pinggy-free.link", ".free.pinggy.link")
    private val notTunnel = setOf(
        "localhost.run", "admin.localhost.run", "www.localhost.run", "pinggy.io", "www.pinggy.io", "dashboard.pinggy.io",
        "pinggy.link", "docs.pinggy.io", "lhr.life", "twitter.com", "github.com",
    )

    /** Returns the first tunnel URL in [output] reduced to scheme + host (no path), or null. */
    fun parse(output: String): String? {
        val clean = ansi.replace(output, "")
        for (m in url.findAll(clean)) {
            val host = m.value.removePrefix("https://").substringBefore('/').lowercase()
            if (host in notTunnel) continue
            if (tunnelSuffixes.none { host.endsWith(it) }) continue
            return "https://$host"
        }
        return null
    }
}

/** Reconnect backoff: 2, 4, 8, … capped at 60 seconds (SPEC §4). */
object Backoff {
    fun delayMs(attempt: Int): Long {
        val a = attempt.coerceIn(1, 10)
        return minOf(60L, 1L shl a) * 1000
    }
}
