package app.hands.device

import android.accessibilityservice.AccessibilityService
import android.view.accessibility.AccessibilityEvent
import android.view.accessibility.AccessibilityWindowInfo
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.first
import android.os.SystemClock

/**
 * THE engine (SPEC §2): the only component that touches the screen. Other components reach it
 * through the static [instance] flow; when it is null every device tool reports [A11Y_OFF_MESSAGE].
 */
class HandsAccessibilityService : AccessibilityService() {

    @Volatile private var lastChangeAt = SystemClock.uptimeMillis()
    @Volatile private var lastStatePkg: String? = null
    private val uiEvents = kotlinx.coroutines.flow.MutableSharedFlow<Unit>(extraBufferCapacity = 1, onBufferOverflow = kotlinx.coroutines.channels.BufferOverflow.DROP_OLDEST)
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
        val ev = event ?: return
        when (ev.eventType) {
            AccessibilityEvent.TYPE_WINDOW_CONTENT_CHANGED,
            AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED,
            AccessibilityEvent.TYPE_WINDOWS_CHANGED -> {
                lastChangeAt = SystemClock.uptimeMillis()
                if (ev.eventType == AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED) {
                    val p = ev.packageName?.toString()
                    if (!ForegroundResolver.isIgnored(p)) lastStatePkg = p
                }
                uiEvents.tryEmit(Unit)
            }
            AccessibilityEvent.TYPE_VIEW_FOCUSED -> uiEvents.tryEmit(Unit)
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

    /** Suspends until the next accessibility event or [maxMs] passes: lets pollers wake the moment the UI changes. */
    suspend fun awaitEvent(maxMs: Long) { kotlinx.coroutines.withTimeoutOrNull(maxMs) { uiEvents.first() } }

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

    /** Package of the foreground application window, or null if unknown (see [ForegroundResolver]). */
    fun foregroundPackage(): String? {
        return try {
            val infos = windows.map { w -> WinInfo(w.type, w.layer, w.isActive, w.isFocused, runCatching { w.root?.packageName?.toString() }.getOrNull()) }
            ForegroundResolver.resolve(infos, lastStatePkg)
                ?: rootInActiveWindow?.packageName?.toString()?.takeUnless { ForegroundResolver.isIgnored(it) }
        } catch (_: Throwable) {
            lastStatePkg?.takeUnless { ForegroundResolver.isIgnored(it) }
        }
    }

    companion object {
        private val mutableInstance = MutableStateFlow<HandsAccessibilityService?>(null)
        val instance: StateFlow<HandsAccessibilityService?> = mutableInstance.asStateFlow()

        /** Mirrors the user's "touch indicators" setting (kept here so the service has no DataStore dependency). */
        @Volatile var indicatorsWanted: Boolean = true
    }
}
