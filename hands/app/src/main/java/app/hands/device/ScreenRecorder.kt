package app.hands.device

import android.content.ContentValues
import android.content.Context
import android.content.Intent
import android.hardware.display.DisplayManager
import android.hardware.display.VirtualDisplay
import android.media.MediaRecorder
import android.media.projection.MediaProjection
import android.media.projection.MediaProjectionManager
import android.net.Uri
import android.os.Build
import android.os.Environment
import android.os.Handler
import android.os.Looper
import android.os.ParcelFileDescriptor
import android.os.SystemClock
import android.provider.MediaStore
import android.view.WindowManager
import app.hands.service.HandsService
import app.hands.ui.ProjectionPermissionActivity
import kotlinx.coroutines.CompletableDeferred
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.TimeoutCancellationException
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext
import kotlinx.coroutines.withTimeout
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import kotlin.math.roundToInt

/**
 * MediaProjection + MediaRecorder screen recording (SPEC §2.10). The user must accept the system
 * dialog once per recording; HandsService temporarily adds the mediaProjection foreground type.
 */
class ScreenRecorder(private val app: Context, private val scope: CoroutineScope) : RecorderApi {

    sealed interface State {
        data object Idle : State
        data object WaitingPermission : State
        data class Recording(val startedAtElapsed: Long, val name: String) : State
    }

    private val _state = MutableStateFlow<State>(State.Idle)
    val state: StateFlow<State> = _state.asStateFlow()
    private val _lastVideo = MutableStateFlow<Uri?>(null)
    /** Uri of the most recent finished recording (for the "open video" link). */
    val lastVideo: StateFlow<Uri?> = _lastVideo.asStateFlow()

    private val lock = Mutex()
    private var permission: CompletableDeferred<Pair<Int, Intent>?>? = null
    private var foregroundReady: CompletableDeferred<Unit>? = null

    private var projection: MediaProjection? = null
    private var recorder: MediaRecorder? = null
    private var display: VirtualDisplay? = null
    private var pfd: ParcelFileDescriptor? = null
    private var uri: Uri? = null
    private var name: String = ""

    // ---- called by ProjectionPermissionActivity / HandsService

    fun onPermissionResult(resultCode: Int, data: Intent?) {
        val p = permission ?: return
        p.complete(if (resultCode == android.app.Activity.RESULT_OK && data != null) resultCode to data else null)
    }

    fun onForegroundReady() { foregroundReady?.complete(Unit) }

    // ---- RecorderApi

    override suspend fun start(): String = lock.withLock {
        if (_state.value is State.Recording) return "Already recording."
        if (!HandsService.isRunning) throw DeviceException("Hands is not running. Turn it on in the app first.")
        val perm = CompletableDeferred<Pair<Int, Intent>?>().also { permission = it }
        _state.value = State.WaitingPermission
        try {
            launchPermissionActivity()
            val grant = try {
                withTimeout(90_000) { perm.await() }
            } catch (_: TimeoutCancellationException) {
                _state.value = State.Idle
                return "Recording was not started: the system permission dialog was not answered within 90 seconds. The user must tap 'Start now'."
            }
            if (grant == null) { _state.value = State.Idle; return "Recording was not started: the user declined the screen-recording permission." }
            val ready = CompletableDeferred<Unit>().also { foregroundReady = it }
            HandsService.recordingMode(app, true)
            try { withTimeout(6_000) { ready.await() } } catch (_: TimeoutCancellationException) {
                _state.value = State.Idle
                HandsService.recordingMode(app, false)
                return "Recording could not start: the foreground service did not switch to recording mode."
            }
            begin(grant.first, grant.second)
        } catch (e: DeviceException) {
            cleanup(); discardPending()
            _state.value = State.Idle
            HandsService.recordingMode(app, false)
            throw e
        } catch (e: Throwable) {
            cleanup(); discardPending()
            _state.value = State.Idle
            HandsService.recordingMode(app, false)
            throw DeviceException("Could not start recording: ${e.message}", e)
        } finally {
            permission = null
            foregroundReady = null
        }
    }

    override suspend fun stop(): String = lock.withLock { stopInternal() }

    private suspend fun stopInternal(): String {
        val st = _state.value as? State.Recording ?: return "Not recording."
        val secs = (SystemClock.elapsedRealtime() - st.startedAtElapsed) / 1000
        val saved = withContext(Dispatchers.IO) { finish() }
        _state.value = State.Idle
        HandsService.recordingMode(app, false)
        return if (saved) "Recording saved to Movies/Hands/${st.name} (${secs}s)." else "Recording stopped, but the file may be incomplete (${secs}s)."
    }

    // ---- internals

    private fun launchPermissionActivity() {
        val intent = Intent(app, ProjectionPermissionActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        // Prefer the accessibility service context: it is allowed to start activities from the background.
        val ctx: Context = HandsAccessibilityService.instance.value ?: app
        try { ctx.startActivity(intent) } catch (_: Throwable) { /* the notification action is the fallback */ }
        HandsService.promptForRecording(app)
    }

    private suspend fun begin(code: Int, data: Intent): String = withContext(Dispatchers.Main) {
        val mpm = app.getSystemService(Context.MEDIA_PROJECTION_SERVICE) as MediaProjectionManager
        val proj = mpm.getMediaProjection(code, data)
        projection = proj
        proj.registerCallback(object : MediaProjection.Callback() {
            override fun onStop() { scope.launch { lock.withLock { if (_state.value is State.Recording) stopInternal() } } }
        }, Handler(Looper.getMainLooper()))

        val wm = app.getSystemService(Context.WINDOW_SERVICE) as WindowManager
        val b = wm.maximumWindowMetrics.bounds
        val longSide = maxOf(b.width(), b.height())
        val scale = minOf(1.0, 1920.0 / longSide)
        val w = ((b.width() * scale).roundToInt() / 2) * 2
        val h = ((b.height() * scale).roundToInt() / 2) * 2
        val dpi = app.resources.displayMetrics.densityDpi

        name = "hands-" + SimpleDateFormat("yyyyMMdd-HHmmss", Locale.US).format(Date()) + ".mp4"
        val values = ContentValues().apply {
            put(MediaStore.Video.Media.DISPLAY_NAME, name)
            put(MediaStore.Video.Media.MIME_TYPE, "video/mp4")
            put(MediaStore.Video.Media.RELATIVE_PATH, Environment.DIRECTORY_MOVIES + "/Hands")
            put(MediaStore.Video.Media.IS_PENDING, 1)
        }
        val u = app.contentResolver.insert(MediaStore.Video.Media.EXTERNAL_CONTENT_URI, values)
            ?: throw DeviceException("Could not create the video file in Movies/Hands")
        uri = u
        val fd = app.contentResolver.openFileDescriptor(u, "w") ?: throw DeviceException("Could not open the video file")
        pfd = fd

        val mr = if (Build.VERSION.SDK_INT >= 31) MediaRecorder(app) else @Suppress("DEPRECATION") MediaRecorder()
        mr.setVideoSource(MediaRecorder.VideoSource.SURFACE)
        mr.setOutputFormat(MediaRecorder.OutputFormat.MPEG_4)
        mr.setVideoEncoder(MediaRecorder.VideoEncoder.H264)
        mr.setVideoSize(w, h)
        mr.setVideoFrameRate(30)
        mr.setVideoEncodingBitRate(6_000_000)
        mr.setOutputFile(fd.fileDescriptor)
        mr.prepare()
        recorder = mr
        display = proj.createVirtualDisplay("hands-rec", w, h, dpi, DisplayManager.VIRTUAL_DISPLAY_FLAG_AUTO_MIRROR, mr.surface, null, null)
        mr.start()
        _state.value = State.Recording(SystemClock.elapsedRealtime(), name)
        "Recording started → Movies/Hands/$name"
    }

    /** Returns true when the file was finalised cleanly. */
    private fun finish(): Boolean {
        var ok = true
        try { recorder?.stop() } catch (_: RuntimeException) { ok = false }
        cleanup()
        uri?.let { u ->
            try {
                app.contentResolver.update(u, ContentValues().apply { put(MediaStore.Video.Media.IS_PENDING, 0) }, null, null)
                _lastVideo.value = u
            } catch (_: Throwable) { ok = false }
        }
        uri = null
        return ok
    }

    /** Removes the half-created MediaStore row after a failed start. */
    private fun discardPending() {
        uri?.let { u -> runCatching { app.contentResolver.delete(u, null, null) } }
        uri = null
    }

    private fun cleanup() {
        runCatching { recorder?.reset(); recorder?.release() }
        runCatching { display?.release() }
        runCatching { projection?.stop() }
        runCatching { pfd?.close() }
        recorder = null; display = null; projection = null; pfd = null
    }
}
