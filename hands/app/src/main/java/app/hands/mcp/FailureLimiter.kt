package app.hands.mcp

/** After [maxFailures] auth failures from one IP within [windowMs], that IP gets 429 for [blockMs] (SPEC §3). */
class FailureLimiter(
    private val clock: () -> Long = System::currentTimeMillis,
    private val maxFailures: Int = 10,
    private val windowMs: Long = 60_000,
    private val blockMs: Long = 300_000,
) {
    private val failures = HashMap<String, ArrayDeque<Long>>()
    private val blockedUntil = HashMap<String, Long>()

    @Synchronized
    fun retryAfterMs(ip: String): Long {
        val until = blockedUntil[ip] ?: return 0
        val left = until - clock()
        if (left <= 0) { blockedUntil.remove(ip); failures.remove(ip); return 0 }
        return left
    }

    @Synchronized
    fun isBlocked(ip: String) = retryAfterMs(ip) > 0

    @Synchronized
    fun recordFailure(ip: String) {
        val now = clock()
        if (failures.size > 1000) { // bound memory against spoofed keys
            blockedUntil.entries.removeAll { it.value <= now }
            failures.entries.removeAll { (k, v) -> k !in blockedUntil && (v.isEmpty() || v.last() < now - windowMs) }
        }
        val q = failures.getOrPut(ip) { ArrayDeque() }
        q.addLast(now)
        while (q.isNotEmpty() && q.first() < now - windowMs) q.removeFirst()
        if (q.size >= maxFailures) blockedUntil[ip] = now + blockMs
        if (failures.size > 2000) failures.clear() // hostile scanning: bound memory
    }
}
