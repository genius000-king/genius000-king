package app.hands.mcp

import android.content.Context
import android.os.Handler
import android.os.Looper
import app.hands.device.HandsAccessibilityService
import android.graphics.BitmapFactory
import app.hands.R
import app.hands.core.log.EventLog
import app.hands.core.settings.Settings
import app.hands.device.AndroidDevice
import app.hands.device.DeviceApi
import app.hands.device.DeviceConfig
import app.hands.device.GestureLabels
import app.hands.device.RecorderApi
import app.hands.device.TouchFeed
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import java.io.ByteArrayOutputStream

sealed interface ServerState {
    data object Stopped : ServerState
    data object Starting : ServerState
    data class Running(val port: Int, val startedAtMs: Long) : ServerState
    data class Error(val message: String) : ServerState
}

/** Owns the McpServer lifetime and the device wiring; observed by the UI and the foreground service. */
class ServerController(
    private val app: Context,
    private val settings: Settings,
    private val log: EventLog,
    recorder: RecorderApi,
    private val version: String,
) {
    val feed = TouchFeed()

    /** Shows what the AI is doing in a pill on the touch overlay (null overlay = indicators off: nothing shown). */
    private val reporter = object : ActivityReporter {
        private val main = Handler(Looper.getMainLooper())
        private val hide = Runnable { overlay()?.status(null) }
        private fun overlay() = HandsAccessibilityService.instance.value?.overlay
        private fun show(text: String) { overlay()?.status(text); main.removeCallbacks(hide); main.postDelayed(hide, IDLE_HIDE_MS) }
        private fun ar(): Boolean = ActivityLabel.isArabic(settings.state.value.language, java.util.Locale.getDefault().language)
        override fun busy(label: String) = show(label)
        override fun idle() { if (!_paused.value) show(ActivityLabel.thinking(ar())) }
        override fun off() { main.removeCallbacks(hide); overlay()?.status(null) }
    }

    private val config = object : DeviceConfig {
        override val maxSide get() = settings.state.value.screenshotMaxSide
        override val touchIndicators get() = settings.state.value.touchIndicators
        override val keepHandsKeyboard get() = settings.state.value.keepHandsKeyboard
    }

    val device: DeviceApi = AndroidDevice(
        app, config, recorder,
        GestureLabels(
            tap = app.getString(R.string.gesture_tap), doubleTap = app.getString(R.string.gesture_double_tap),
            longPress = app.getString(R.string.gesture_long_press), swipe = app.getString(R.string.gesture_swipe),
            drag = app.getString(R.string.gesture_drag), pinch = app.getString(R.string.gesture_pinch),
            type = app.getString(R.string.gesture_type),
        ),
        feed,
    )

    private companion object { const val IDLE_HIDE_MS = 20_000L }

    private val _state = MutableStateFlow<ServerState>(ServerState.Stopped)
    val state: StateFlow<ServerState> = _state.asStateFlow()
    private var server: McpServer? = null

    private val _paused = MutableStateFlow(false)
    /** AI control paused by the owner: server and tunnel keep running (links unchanged), tool calls are refused. Not persisted. */
    val paused: StateFlow<Boolean> = _paused.asStateFlow()

    fun setPaused(on: Boolean) {
        if (_paused.value == on) return
        _paused.value = on
        if (on) reporter.off()
        log.add(if (on) "pause" else "resume", "", 0, true)
    }

    @Synchronized
    fun start() {
        if (_state.value is ServerState.Running || _state.value is ServerState.Starting) return
        _state.value = ServerState.Starting
        val s = settings.state.value
        try {
            _paused.value = false // control always resumes on a fresh server start
            val dispatcher = McpDispatcher(ToolRegistry(device, { if (settings.state.value.visiblePace) PaceGate.DEFAULT_GAP_MS else 0L }, reporter, { ActivityLabel.isArabic(settings.state.value.language, java.util.Locale.getDefault().language) }), log, version, ::thumbnail, isPaused = { _paused.value })
            val srv = McpServer(s.port, { settings.state.value.token }, dispatcher, log, version, LiveStream(device, feed))
            srv.start()
            server = srv
            _state.value = ServerState.Running(s.port, System.currentTimeMillis())
        } catch (e: Throwable) {
            server = null
            _state.value = ServerState.Error(e.message ?: e.javaClass.simpleName)
        }
    }

    @Synchronized
    fun stop() {
        server?.stop()
        reporter.off()
        server = null
        _paused.value = false
        _state.value = ServerState.Stopped
    }

    /** 360px JPEG thumbnail kept in the activity log for screenshot rows. */
    private fun thumbnail(jpeg: ByteArray): ByteArray? = try {
        val o = BitmapFactory.Options().apply { inJustDecodeBounds = true }
        BitmapFactory.decodeByteArray(jpeg, 0, jpeg.size, o)
        val longSide = maxOf(o.outWidth, o.outHeight)
        var sample = 1
        while (longSide / (sample * 2) >= 360) sample *= 2
        val bmp = BitmapFactory.decodeByteArray(jpeg, 0, jpeg.size, BitmapFactory.Options().apply { inSampleSize = sample })
        val k = 360f / maxOf(bmp.width, bmp.height)
        val scaled = if (k < 1f) android.graphics.Bitmap.createScaledBitmap(bmp, (bmp.width * k).toInt().coerceAtLeast(1), (bmp.height * k).toInt().coerceAtLeast(1), true) else bmp
        val out = ByteArrayOutputStream()
        scaled.compress(android.graphics.Bitmap.CompressFormat.JPEG, 70, out)
        out.toByteArray()
    } catch (_: Throwable) { null }
}
