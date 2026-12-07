package app.hands.service

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import android.net.wifi.WifiManager
import android.os.Build
import android.os.IBinder
import android.os.PowerManager
import androidx.core.app.NotificationCompat
import androidx.core.content.ContextCompat
import app.hands.R
import app.hands.graph
import app.hands.mcp.ServerState
import app.hands.ui.MainActivity
import app.hands.ui.ProjectionPermissionActivity
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.FlowPreview
import kotlinx.coroutines.Job
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.debounce
import kotlinx.coroutines.flow.distinctUntilChanged
import app.hands.tunnel.TunnelProviders
import kotlinx.coroutines.launch

/**
 * Foreground service that owns the MCP server (+ tunnel) and the wake/Wi-Fi locks (SPEC §5).
 * The notification carries the kill switch ("Stop") and "Copy link".
 */
class HandsService : Service() {
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Main.immediate)
    private var wake: PowerManager.WakeLock? = null
    private var wifi: WifiManager.WifiLock? = null
    private var notifJob: Job? = null
    private var tunnelJob: Job? = null
    private var started = false
    private var recording = false

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        when (intent?.action) {
            ACTION_STOP -> { shutdown(); return START_NOT_STICKY }
            ACTION_PAUSE -> { applicationContext.graph.server.setPaused(true); ensureForegroundIfNeeded(); return START_NOT_STICKY }
            ACTION_RESUME -> { applicationContext.graph.server.setPaused(false); ensureForegroundIfNeeded(); return START_NOT_STICKY }
            ACTION_COPY -> { copyLink(); ensureForegroundIfNeeded(); return START_NOT_STICKY }
            ACTION_REC_ON -> { recording = true; startFg(); applicationContext.graph.recorder.onForegroundReady(); return START_NOT_STICKY }
            ACTION_REC_OFF -> { recording = false; startFg(); return START_NOT_STICKY }
            ACTION_REC_PROMPT -> { showRecordingPrompt(); ensureForegroundIfNeeded(); return START_NOT_STICKY }
            else -> startRunning()
        }
        return START_NOT_STICKY
    }

    private fun ensureForegroundIfNeeded() { if (!started) startFg() }

    private fun startRunning() {
        startFg()
        if (started) return
        started = true
        isRunningFlag = true
        acquireLocks()
        val g = applicationContext.graph
        scope.launch {
            g.settings.ready()
            g.settings.setWasRunning(true)
            g.server.start()
        }
        observeNotification()
        observeTunnel()
    }

    /** Remote access toggle / provider / port changes start, restart or stop the SSH tunnel. */
    private fun observeTunnel() {
        val g = applicationContext.graph
        tunnelJob?.cancel()
        tunnelJob = scope.launch {
            combine(g.settings.state, g.server.state) { s, st -> Triple(s.remoteEnabled && st is ServerState.Running, s.tunnelProvider, (st as? ServerState.Running)?.port ?: s.port) }
                .distinctUntilChanged()
                .collect { (active, provider, port) ->
                    if (active) g.tunnel.start(TunnelProviders.byId(provider), port) else g.tunnel.stop()
                }
        }
    }

    @OptIn(FlowPreview::class)
    private fun observeNotification() {
        val g = applicationContext.graph
        notifJob?.cancel()
        notifJob = scope.launch {
            combine(g.server.state, g.eventLog.events, g.connection, g.server.paused) { s, e, c, p -> listOf(s, e.firstOrNull(), c, p) }
                .debounce(400)
                .collect { notify(buildNotification()) }
        }
    }

    private fun startFg() {
        val n = buildNotification()
        if (Build.VERSION.SDK_INT >= 34) {
            val type = ServiceInfo.FOREGROUND_SERVICE_TYPE_SPECIAL_USE or
                (if (recording) ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PROJECTION else 0)
            startForeground(NOTIF_ID, n, type)
        } else if (recording) {
            startForeground(NOTIF_ID, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PROJECTION)
        } else {
            startForeground(NOTIF_ID, n)
        }
    }

    private fun notify(n: Notification) {
        getSystemService(NotificationManager::class.java).notify(NOTIF_ID, n)
    }

    private fun channels() {
        val nm = getSystemService(NotificationManager::class.java)
        nm.createNotificationChannel(NotificationChannel(CH_ACTIVE, getString(R.string.notif_channel_active), NotificationManager.IMPORTANCE_LOW).apply { setShowBadge(false) })
        nm.createNotificationChannel(NotificationChannel(CH_PROMPT, getString(R.string.notif_channel_prompt), NotificationManager.IMPORTANCE_HIGH))
    }

    private fun buildNotification(): Notification {
        channels()
        val g = applicationContext.graph
        val state = g.server.state.value
        val conn = g.connection.value
        val last = g.eventLog.events.value.firstOrNull()
        val stateLine = when (state) {
            is ServerState.Running -> if (conn.remoteUrl != null) getString(R.string.notif_state_remote) else if (conn.ip != null) getString(R.string.notif_state_local, conn.ip, state.port.toString()) else getString(R.string.notif_state_no_wifi)
            is ServerState.Error -> getString(R.string.notif_state_error, state.message)
            else -> getString(R.string.notif_state_starting)
        }
        val paused = g.server.paused.value && state is ServerState.Running
        val text = if (paused) getString(R.string.notif_state_paused) else if (last != null) "$stateLine · ${last.tool}" else stateLine
        val open = PendingIntent.getActivity(this, 0, Intent(this, MainActivity::class.java), PendingIntent.FLAG_IMMUTABLE)
        val stop = PendingIntent.getService(this, 1, Intent(this, HandsService::class.java).setAction(ACTION_STOP), PendingIntent.FLAG_IMMUTABLE)
        val pauseIntent = PendingIntent.getService(this, 4, Intent(this, HandsService::class.java).setAction(if (paused) ACTION_RESUME else ACTION_PAUSE), PendingIntent.FLAG_IMMUTABLE)
        val copy = PendingIntent.getService(this, 2, Intent(this, HandsService::class.java).setAction(ACTION_COPY), PendingIntent.FLAG_IMMUTABLE)
        return NotificationCompat.Builder(this, CH_ACTIVE)
            .setSmallIcon(R.drawable.ic_stat_hands)
            .setContentTitle(getString(R.string.notif_title))
            .setContentText(text)
            .setStyle(NotificationCompat.BigTextStyle().bigText(text))
            .setOngoing(true)
            .setOnlyAlertOnce(true)
            .setContentIntent(open)
            .setCategory(NotificationCompat.CATEGORY_SERVICE)
            .addAction(0, getString(if (paused) R.string.notif_resume else R.string.notif_pause), pauseIntent)
            .addAction(0, getString(R.string.notif_stop), stop)
            .addAction(0, getString(R.string.notif_copy), copy)
            .build()
    }

    private fun showRecordingPrompt() {
        channels()
        val pi = PendingIntent.getActivity(
            this, 3,
            Intent(this, ProjectionPermissionActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK),
            PendingIntent.FLAG_IMMUTABLE,
        )
        val n = NotificationCompat.Builder(this, CH_PROMPT)
            .setSmallIcon(R.drawable.ic_stat_hands)
            .setContentTitle(getString(R.string.notif_record_title))
            .setContentText(getString(R.string.notif_record_text))
            .setPriority(NotificationCompat.PRIORITY_HIGH)
            .setCategory(NotificationCompat.CATEGORY_CALL)
            .setContentIntent(pi)
            .setFullScreenIntent(pi, true)
            .setAutoCancel(true)
            .setTimeoutAfter(90_000)
            .build()
        getSystemService(NotificationManager::class.java).notify(NOTIF_PROMPT, n)
    }

    private fun copyLink() {
        val c = applicationContext.graph.connection.value
        val url = c.remoteUrl ?: c.localUrl ?: return
        (getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager).setPrimaryClip(ClipData.newPlainText("Hands link", url))
    }

    @Suppress("DEPRECATION")
    private fun acquireLocks() {
        if (wake == null) {
            wake = (getSystemService(POWER_SERVICE) as PowerManager).newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "hands:server").apply { setReferenceCounted(false); acquire() }
        }
        if (wifi == null) {
            val wm = applicationContext.getSystemService(WIFI_SERVICE) as WifiManager
            wifi = wm.createWifiLock(WifiManager.WIFI_MODE_FULL_HIGH_PERF, "hands:wifi").apply { setReferenceCounted(false); acquire() }
        }
    }

    private fun releaseLocks() {
        runCatching { wake?.takeIf { it.isHeld }?.release() }
        runCatching { wifi?.takeIf { it.isHeld }?.release() }
        wake = null; wifi = null
    }

    /** Kill switch: stops server, tunnel, recording. */
    private fun shutdown() {
        val g = applicationContext.graph
        val rec = g.recorder
        scope.launch {
            runCatching { if (rec.state.value is app.hands.device.ScreenRecorder.State.Recording) rec.stop() }
            tunnelJob?.cancel()
            g.tunnel.stop()
            g.server.stop()
            g.settings.setWasRunning(false)
            started = false
            isRunningFlag = false
            releaseLocks()
            getSystemService(NotificationManager::class.java).cancel(NOTIF_PROMPT)
            stopForeground(STOP_FOREGROUND_REMOVE)
            stopSelf()
        }
    }

    override fun onDestroy() {
        isRunningFlag = false
        started = false
        notifJob?.cancel()
        tunnelJob?.cancel()
        runCatching { applicationContext.graph.tunnel.stop(); applicationContext.graph.server.stop() }
        releaseLocks()
        scope.cancel()
        super.onDestroy()
    }

    companion object {
        const val ACTION_START = "app.hands.START"
        const val ACTION_STOP = "app.hands.STOP"
        const val ACTION_COPY = "app.hands.COPY"
        const val ACTION_PAUSE = "app.hands.PAUSE"
        const val ACTION_RESUME = "app.hands.RESUME"
        const val ACTION_REC_ON = "app.hands.REC_ON"
        const val ACTION_REC_OFF = "app.hands.REC_OFF"
        const val ACTION_REC_PROMPT = "app.hands.REC_PROMPT"
        private const val CH_ACTIVE = "hands_active"
        private const val CH_PROMPT = "hands_prompt"
        private const val NOTIF_ID = 1
        private const val NOTIF_PROMPT = 2

        @Volatile private var isRunningFlag = false
        val isRunning: Boolean get() = isRunningFlag

        fun start(ctx: Context) {
            ContextCompat.startForegroundService(ctx, Intent(ctx, HandsService::class.java).setAction(ACTION_START))
        }

        fun stop(ctx: Context) {
            ctx.startService(Intent(ctx, HandsService::class.java).setAction(ACTION_STOP))
        }

        fun recordingMode(ctx: Context, on: Boolean) {
            ContextCompat.startForegroundService(ctx, Intent(ctx, HandsService::class.java).setAction(if (on) ACTION_REC_ON else ACTION_REC_OFF))
        }

        fun promptForRecording(ctx: Context) {
            ContextCompat.startForegroundService(ctx, Intent(ctx, HandsService::class.java).setAction(ACTION_REC_PROMPT))
        }
    }
}
