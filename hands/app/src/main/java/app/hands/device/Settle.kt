package app.hands.device

import kotlin.coroutines.AbstractCoroutineContextElement
import kotlin.coroutines.CoroutineContext

enum class SettleMode { Auto, None }

/**
 * Per-call settle policy carried in the coroutine context so every action tool can honour
 * `settle: "auto"|"none"` without changing the [DeviceApi] signatures. [quietMs] null = engine default.
 */
class SettleContext(val mode: SettleMode, val quietMs: Long? = null, val maxMs: Long? = null) : AbstractCoroutineContextElement(Key) {
    companion object Key : CoroutineContext.Key<SettleContext> {
        const val DEFAULT_QUIET_MS = 80L
        const val DEFAULT_MAX_MS = 800L
        const val BATCH_QUIET_MS = 80L

        fun parse(v: String?): SettleMode? = when (v?.trim()?.lowercase()) {
            null, "" -> null
            "auto" -> SettleMode.Auto
            "none" -> SettleMode.None
            else -> throw IllegalArgumentException("settle must be 'auto' or 'none'")
        }
    }
}

/** Per-call timing collected by the device layer, printed as the `⏱` line of every tool result. */
class CallTiming : AbstractCoroutineContextElement(Key) {
    @Volatile var gestureMs = 0L
    @Volatile var settleMs = 0L
    @Volatile var encodeMs = 0L

    fun format(totalMs: Long): String {
        val parts = ArrayList<String>(3)
        if (gestureMs > 0) parts += "gesture $gestureMs"
        if (settleMs > 0) parts += "settle $settleMs"
        if (encodeMs > 0) parts += "encode $encodeMs"
        return "⏱ $totalMs ms" + if (parts.isEmpty()) "" else " (${parts.joinToString(", ")})"
    }

    companion object Key : CoroutineContext.Key<CallTiming>
}

/**
 * Screenshot rate limiting: waits only the REMAINING part of the minimum interval (measured from the previous
 * request). Starts optimistic and learns the slower interval if the system reports "interval too short".
 */
class CaptureThrottle(initialMs: Long = 350, private val slowMs: Long = 1050) {
    @Volatile var minIntervalMs: Long = initialMs
        private set
    private var lastAt = Long.MIN_VALUE / 2

    fun waitMs(now: Long): Long = (lastAt + minIntervalMs - now).coerceAtLeast(0)
    fun mark(now: Long) { lastAt = now }
    fun intervalTooShort(now: Long) { minIntervalMs = slowMs; lastAt = now }
}

/** Polls [check] every [stepMs] until it is true or [timeoutMs] passes; returns whether it became true. */
suspend fun awaitCondition(timeoutMs: Long, stepMs: Long, nowMs: () -> Long, sleep: (suspend (Long) -> Unit)? = null, check: suspend () -> Boolean): Boolean {
    val end = nowMs() + timeoutMs
    while (true) {
        if (check()) return true
        if (nowMs() >= end) return false
        if (sleep != null) sleep(stepMs) else kotlinx.coroutines.delay(stepMs)
    }
}
