package app.hands.ui

import androidx.compose.runtime.compositionLocalOf
import app.hands.core.log.LogEvent
import app.hands.core.settings.SettingsState
import app.hands.device.ScreenRecorder
import app.hands.mcp.ServerState
import app.hands.tunnel.TunnelState

data class Perms(
    val accessibility: Boolean = false,
    val notifications: Boolean = false,
    val battery: Boolean = false,
    val files: Boolean = false,
    val keyboard: Boolean = false,
)

enum class PermKind { Accessibility, Notifications, Battery, Files, Keyboard }

enum class SheetKind { Connect, Log }

/** Everything the screens render. Plain data so Roborazzi tests can feed any combination. */
data class UiState(
    val perms: Perms = Perms(),
    val showOnboarding: Boolean = false,
    val server: ServerState = ServerState.Stopped,
    val ip: String? = null,
    val localUrl: String? = null,
    val remoteUrl: String? = null,
    val tunnel: TunnelState = TunnelState.Idle,
    val settings: SettingsState = SettingsState(loaded = true, token = "demo"),
    val events: List<LogEvent> = emptyList(),
    val actionCount: Int = 0,
    val clients: Int = 0,
    val recording: ScreenRecorder.State = ScreenRecorder.State.Idle,
    val hasLastVideo: Boolean = false,
    val version: String = "1.0",
    val paused: Boolean = false,
) {
    val running: Boolean get() = server is ServerState.Running
    val starting: Boolean get() = server is ServerState.Starting
}

interface UiActions {
    fun toggleServer(on: Boolean) {}
    fun setPaused(on: Boolean) {}
    fun grant(kind: PermKind) {}
    fun finishOnboarding() {}
    fun reopenOnboarding() {}
    fun copy(text: String) {}
    fun setRemote(on: Boolean) {}
    fun retryTunnel() {}
    fun setPort(p: Int) {}
    fun setTouchIndicators(on: Boolean) {}
    fun setKeepRunning(on: Boolean) {}
    fun setKeepHandsKeyboard(on: Boolean) {}
    fun setVisiblePace(on: Boolean) {}
    fun setProvider(id: String) {}
    fun setMaxSide(v: Int) {}
    fun setLanguage(l: String) {}
    fun regenerateToken() {}
    fun startRecording() {}
    fun stopRecording() {}
    fun openLastVideo() {}
    fun openRecordings() {}
    fun openLive(url: String) {}
}

object NoActions : UiActions

/** Fixed "now" for deterministic screenshots; null = real clock. */
val LocalNowOverride = compositionLocalOf<Long?> { null }
