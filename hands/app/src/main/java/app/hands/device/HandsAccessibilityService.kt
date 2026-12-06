package app.hands.device

import android.accessibilityservice.AccessibilityService
import android.view.accessibility.AccessibilityEvent
import android.view.accessibility.AccessibilityWindowInfo
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import android.os.SystemClock

/**
 * THE engine (SPEC §2): the only component that touches the screen. Other components reach it
 * through the static [instance] flow; when it is null every device tool reports [A11Y_OFF_MESSAGE].
 */
class HandsAccessibilityService : AccessibilityService() {

    @Volatile private var lastChangeAt = SystemClock.uptimeMillis()
    var overlay: TouchOverlay? = null
        private set

    override fun onServiceConnected() {
        super.onServiceConnected()
        overlay = TouchOverlay(this)
        mutableInstance.value = this
        applyIndicatorSetting()
    }

    /** Called when the "touch indicators" setting changes, and on connect. */
    fun applyIndicatorSetting() {
        if (indicatorsWanted) overlay?.attach() else overlay?.detach()
    }

    override fun onAccessibilityEvent(event: AccessibilityEvent?) {
        when (event?.eventType) {
            AccessibilityEvent.TYPE_WINDOW_CONTENT_CHANGED,
            AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED,
            AccessibilityEvent.TYPE_WINDOWS_CHANGED -> lastChangeAt = SystemClock.uptimeMillis()
        }
    }

    override fun onInterrupt() = Unit

    override fun onUnbind(intent: android.content.Intent?): Boolean {
        overlay?.detach()
        overlay = null
        if (mutableInstance.value === this) mutableInstance.value = null
        return super.onUnbind(intent)
    }

    override fun onDestroy() {
        if (mutableInstance.value === this) mutableInstance.value = null
        super.onDestroy()
    }

    /** Suspend until no window change for [quietMs], at most [maxMs]. Returns true if it settled. */
    suspend fun awaitSettled(quietMs: Long = 350, maxMs: Long = 2500): Boolean {
        val begin = SystemClock.uptimeMillis()
        lastChangeAt = maxOf(lastChangeAt, begin) // an action just happened: require a full quiet window after it
        while (true) {
            val now = SystemClock.uptimeMillis()
            if (now - lastChangeAt >= quietMs) return true
            if (now - begin >= maxMs) return false
            delay(25)
        }
    }

    /** Package of the foreground application window, or null if unknown. */
    fun foregroundPackage(): String? {
        return try {
            val apps = windows.filter { it.type == AccessibilityWindowInfo.TYPE_APPLICATION }
            val w = apps.firstOrNull { it.isActive } ?: apps.firstOrNull { it.isFocused } ?: apps.maxByOrNull { it.layer }
            w?.root?.packageName?.toString() ?: rootInActiveWindow?.packageName?.toString()
        } catch (_: Throwable) {
            null
        }
    }

    companion object {
        private val mutableInstance = MutableStateFlow<HandsAccessibilityService?>(null)
        val instance: StateFlow<HandsAccessibilityService?> = mutableInstance.asStateFlow()

        /** Mirrors the user's "touch indicators" setting (kept here so the service has no DataStore dependency). */
        @Volatile var indicatorsWanted: Boolean = true
    }
}
