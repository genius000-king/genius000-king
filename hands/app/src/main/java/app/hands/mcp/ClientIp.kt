package app.hands.mcp

/**
 * Picks the rate-limit key for a request. Requests from the local tunnel arrive from loopback; the tunnel
 * provider appends the real peer to X-Forwarded-For, so the LAST entry is the one we can trust. The first
 * entry is client-supplied and must never be used as the key.
 */
object ClientIp {
    fun resolve(remoteHost: String, forwardedFor: String?): String {
        val loopback = remoteHost == "127.0.0.1" || remoteHost == "::1" || remoteHost == "localhost"
        if (!loopback) return remoteHost
        val last = forwardedFor?.split(',')?.map { it.trim() }?.lastOrNull { it.isNotEmpty() }
        return last ?: remoteHost
    }
}
