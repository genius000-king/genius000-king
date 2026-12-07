package app.hands.ui

import android.Manifest
import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.provider.Settings
import androidx.activity.ComponentActivity
import androidx.activity.SystemBarStyle
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.lifecycleScope
import androidx.lifecycle.repeatOnLifecycle
import app.hands.BuildConfig
import app.hands.R
import app.hands.device.HandsAccessibilityService
import app.hands.graph
import app.hands.service.HandsService
import app.hands.tunnel.TunnelProviders
import app.hands.ui.theme.HandsTheme
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.launch

class MainActivity : ComponentActivity() {
    private val perms = MutableStateFlow(Perms())
    private val forceOnboarding = MutableStateFlow(false)
    private val toasts = MutableStateFlow<String?>(null)

    override fun attachBaseContext(newBase: Context) = super.attachBaseContext(LocaleHelper.wrap(newBase))

    private val notifLauncher = registerForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        refreshPerms()
        if (!granted && Build.VERSION.SDK_INT >= 33 && !shouldShowRequestPermissionRationale(Manifest.permission.POST_NOTIFICATIONS)) {
            startActivity(Intent(Settings.ACTION_APP_NOTIFICATION_SETTINGS).putExtra(Settings.EXTRA_APP_PACKAGE, packageName))
        }
    }

    private fun refreshPerms() { perms.value = Permissions.read(this) }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val dark = SystemBarStyle.dark(android.graphics.Color.TRANSPARENT)
        enableEdgeToEdge(statusBarStyle = dark, navigationBarStyle = dark)
        val g = graph
        refreshPerms()
        app.hands.core.log.CrashLog.take(this)?.let(::showCrashReport)

        // restore a running server when the user left it on ("Keep running")
        lifecycleScope.launch {
            val s = g.settings.ready()
            if (s.keepRunning && s.wasRunning && Permissions.accessibilityEnabled(this@MainActivity) && !HandsService.isRunning) HandsService.start(this@MainActivity)
        }
        lifecycleScope.launch {
            repeatOnLifecycle(Lifecycle.State.STARTED) { g.tunnel.linkChanged.collect { toasts.value = getString(R.string.remote_link_changed) } }
        }

        val actions = LiveActions()
        setContent {
            HandsTheme {
                val state by remember { UiStateBuilder.flow(g, perms, forceOnboarding, BuildConfig.VERSION_NAME) }.collectAsStateWithLifecycle(UiState())
                val toast by toasts.collectAsStateWithLifecycle()
                AppRoot(state, actions, toast, onToastDone = { toasts.value = null })
            }
        }
    }

    /** The previous run crashed: show the saved report so the user can copy and send it. */
    private fun showCrashReport(report: String) {
        // copy right away too: if the app dies again before the dialog is read, the report is still in the clipboard
        runCatching { (getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager).setPrimaryClip(ClipData.newPlainText("Hands crash", report)) }
        android.app.AlertDialog.Builder(this)
            .setTitle(R.string.crash_title)
            .setMessage(report.take(3000))
            .setPositiveButton(R.string.crash_copy) { _, _ ->
                (getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager).setPrimaryClip(ClipData.newPlainText("Hands crash", report))
            }
            .setNegativeButton(android.R.string.cancel, null)
            .show()
    }

    override fun onResume() {
        super.onResume()
        refreshPerms()
    }

    private inner class LiveActions : UiActions {
        private val g get() = graph
        private fun launch(block: suspend () -> Unit) { g.scope.launch { block() } }

        override fun setPaused(on: Boolean) { g.server.setPaused(on) }

        override fun toggleServer(on: Boolean) { if (on) HandsService.start(this@MainActivity) else HandsService.stop(this@MainActivity) }

        override fun grant(kind: PermKind) {
            val pkg = Uri.parse("package:$packageName")
            when (kind) {
                PermKind.Accessibility -> startActivity(Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS))
                PermKind.Keyboard -> runCatching { startActivity(Intent(Settings.ACTION_INPUT_METHOD_SETTINGS)) }
                PermKind.Notifications -> if (Build.VERSION.SDK_INT >= 33) notifLauncher.launch(Manifest.permission.POST_NOTIFICATIONS)
                PermKind.Battery -> runCatching { startActivity(Intent(Settings.ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS, pkg)) }
                    .onFailure { startActivity(Intent(Settings.ACTION_IGNORE_BATTERY_OPTIMIZATION_SETTINGS)) }
                PermKind.Files -> runCatching { startActivity(Intent(Settings.ACTION_MANAGE_APP_ALL_FILES_ACCESS_PERMISSION, pkg)) }
                    .onFailure { startActivity(Intent(Settings.ACTION_MANAGE_ALL_FILES_ACCESS_PERMISSION)) }
            }
        }

        override fun finishOnboarding() { forceOnboarding.value = false; launch { g.settings.setOnboardingDone(true) } }
        override fun reopenOnboarding() { forceOnboarding.value = true }

        override fun copy(text: String) {
            (getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager).setPrimaryClip(ClipData.newPlainText("Hands", text))
        }

        override fun setRemote(on: Boolean) { launch { g.settings.setRemoteEnabled(on) } }
        override fun retryTunnel() {
            val s = g.settings.state.value
            g.tunnel.retryNow(TunnelProviders.byId(s.tunnelProvider), s.port)
        }
        override fun setPort(p: Int) { launch { g.settings.setPort(p) } }
        override fun setTouchIndicators(on: Boolean) {
            HandsAccessibilityService.indicatorsWanted = on
            HandsAccessibilityService.instance.value?.applyIndicatorSetting()
            launch { g.settings.setTouchIndicators(on) }
        }
        override fun setKeepRunning(on: Boolean) { launch { g.settings.setKeepRunning(on) } }
        override fun setKeepHandsKeyboard(on: Boolean) { launch { g.settings.setKeepHandsKeyboard(on) } }
        override fun setVisiblePace(on: Boolean) { launch { g.settings.setVisiblePace(on) } }
        override fun setProvider(id: String) { launch { g.settings.setTunnelProvider(id) } }
        override fun setMaxSide(v: Int) { launch { g.settings.setScreenshotMaxSide(v) } }
        override fun setLanguage(l: String) {
            LocaleHelper.save(this@MainActivity, l)
            launch { g.settings.setLanguage(l); runOnUiThread { recreate() } }
        }
        override fun regenerateToken() { launch { g.settings.regenerateToken() } }

        override fun startRecording() {
            if (!HandsService.isRunning) { toasts.value = getString(R.string.link_needs_on); return }
            launch { runCatching { g.recorder.start() } }
        }
        override fun stopRecording() { launch { runCatching { g.recorder.stop() } } }
        override fun openLastVideo() {
            val u = g.recorder.lastVideo.value ?: return
            runCatching { startActivity(Intent(Intent.ACTION_VIEW).setDataAndType(u, "video/mp4").addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)) }
        }
        override fun openRecordings() {
            runCatching { startActivity(Intent(Intent.ACTION_VIEW).setDataAndType(android.provider.MediaStore.Video.Media.EXTERNAL_CONTENT_URI, "video/*").addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) }
        }
        override fun openLive(url: String) { runCatching { startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url))) } }
    }
}
