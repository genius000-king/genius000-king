package app.hands.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.test.junit4.ComposeContentTestRule
import androidx.compose.ui.test.onRoot
import androidx.compose.ui.unit.dp
import app.hands.core.log.LogEvent
import app.hands.core.settings.SettingsState
import app.hands.device.ScreenRecorder
import app.hands.mcp.ServerState
import app.hands.tunnel.TunnelState
import app.hands.ui.components.LocalEnterAnimations
import app.hands.ui.theme.HandsTheme
import com.github.takahirom.roborazzi.captureRoboImage

const val NOW = 1_800_000_000_000L
const val TOKEN = "k3J9xQ2mVb7LdP0aTnYw4RzUeHs8CfGiOq1XvBt6MoE"

fun fakeEvents(): List<LogEvent> {
    fun ev(id: Long, agoS: Long, tool: String, summary: String, ms: Long, ok: Boolean = true, err: String? = null, thumb: ByteArray? = null) =
        LogEvent(id, NOW - agoS * 1000, tool, summary, ms, ok, err, thumb)
    val bmp = android.graphics.Bitmap.createBitmap(120, 260, android.graphics.Bitmap.Config.ARGB_8888)
    bmp.eraseColor(android.graphics.Color.DKGRAY)
    val out = java.io.ByteArrayOutputStream(); bmp.compress(android.graphics.Bitmap.CompressFormat.JPEG, 60, out)
    return listOf(
        ev(8, 2, "tap_element", "query=\"Send\"", 612),
        ev(7, 5, "type_text", "text=\"مرحبا، كيف حالك؟\" submit=true", 280),
        ev(6, 9, "screenshot", "grid=true", 1184, thumb = out.toByteArray()),
        ev(5, 21, "swipe", "x1=540 y1=1700 x2=540 y2=600 duration_ms=300", 840),
        ev(4, 34, "open_app", "name=\"whatsapp\"", 2210),
        ev(3, 61, "tap", "x=312 y=1480", 410, ok = false, err = "gesture was cancelled by the system"),
        ev(2, 140, "get_ui_tree", "", 95),
        ev(1, 3700, "device_info", "", 30),
    )
}

fun baseState(): UiState = UiState(
    perms = Perms(accessibility = true, notifications = true, battery = false, files = false),
    showOnboarding = false,
    settings = SettingsState(loaded = true, token = TOKEN, onboardingDone = true),
    version = "1.0",
    ip = "192.168.1.23",
    localUrl = "http://192.168.1.23:8765/mcp/$TOKEN",
)

fun runningState(remote: Boolean = false): UiState = baseState().copy(
    server = ServerState.Running(8765, NOW - 754_000),
    remoteUrl = if (remote) "https://a1b2c3d4e5f6a7.lhr.life/mcp/$TOKEN" else null,
    tunnel = if (remote) TunnelState.Connected("https://a1b2c3d4e5f6a7.lhr.life") else TunnelState.Idle,
    settings = baseState().settings.copy(remoteEnabled = remote),
    events = fakeEvents(),
    actionCount = 42,
    clients = 2,
)

/** Renders [content] on a fake status bar strip and waits for entrance animations to settle. */
fun ComposeContentTestRule.shot(path: String, settleMs: Long = 1600, content: @Composable () -> Unit) {
    mainClock.autoAdvance = false
    setContent {
        CompositionLocalProvider(LocalNowOverride provides NOW) {
            HandsTheme {
                Box(Modifier.fillMaxSize().background(Color(0xFF0D0D0E)).padding(top = 28.dp, bottom = 22.dp)) { content() }
            }
        }
    }
    mainClock.advanceTimeBy(settleMs)
    onRoot().captureRoboImage("../docs/screens/$path")
}
