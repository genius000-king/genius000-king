package app.hands.device

import kotlin.coroutines.AbstractCoroutineContextElement
import kotlin.coroutines.CoroutineContext

enum class SettleMode { Auto, None }

/**
 * Per-call settle policy carried in the coroutine context so every action tool can honour
 * `settle: "auto"|"none"` without changing the [DeviceApi] signatures. [quietMs] null = engine default.
 */
class SettleContext(val mode: SettleMode, val quietMs: Long? = null) : AbstractCoroutineContextElement(Key) {
    companion object Key : CoroutineContext.Key<SettleContext> {
        const val DEFAULT_QUIET_MS = 200L
        const val DEFAULT_MAX_MS = 1500L
        const val BATCH_QUIET_MS = 150L

        fun parse(v: String?): SettleMode? = when (v?.trim()?.lowercase()) {
            null, "" -> null
            "auto" -> SettleMode.Auto
            "none" -> SettleMode.None
            else -> throw IllegalArgumentException("settle must be 'auto' or 'none'")
        }
    }
}
