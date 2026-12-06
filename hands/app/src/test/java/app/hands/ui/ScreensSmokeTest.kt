package app.hands.ui

import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.assertIsEnabled
import androidx.compose.ui.test.assertIsNotEnabled
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.performClick
import app.hands.core.log.LogEvent
import app.hands.core.settings.SettingsState
import app.hands.mcp.ServerState
import app.hands.tunnel.TunnelState
import app.hands.ui.components.LocalEnterAnimations
import app.hands.ui.theme.HandsTheme
import org.junit.Assert.assertEquals
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode

private const val T = "k3J9xQ2mVb7LdP0aTnYw4RzUeHs8CfGiOq1XvBt6MoE"
private const val NOWMS = 1_800_000_000_000L

private fun st(running: Boolean = false, remote: Boolean = false, onboarding: Boolean = false, a11y: Boolean = true) = UiState(
    perms = Perms(accessibility = a11y),
    showOnboarding = onboarding,
    settings = SettingsState(loaded = true, token = T, onboardingDone = true, remoteEnabled = remote),
    server = if (running) ServerState.Running(8765, NOWMS - 5000) else ServerState.Stopped,
    ip = "192.168.1.23",
    localUrl = "http://192.168.1.23:8765/mcp/$T",
    remoteUrl = if (remote) "https://abc.lhr.life/mcp/$T" else null,
    tunnel = if (remote) TunnelState.Connected("https://abc.lhr.life") else TunnelState.Idle,
    events = listOf(LogEvent(1, NOWMS - 2000, "tap_element", "query=\"Send\"", 612, true, null, null), LogEvent(2, NOWMS - 9000, "tap", "x=1 y=2", 90, false, "cancelled", null)),
    actionCount = 7, clients = 1,
)

/** Layout/semantics smoke tests in Robolectric LEGACY mode: every screen composes, lays out and responds to clicks without crashing. */
@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.LEGACY)
@Config(sdk = [34], qualifiers = "w360dp-h780dp-xxhdpi")
class ScreensSmokeEnTest {
    @get:Rule val rule = createComposeRule()

    private fun show(state: UiState, actions: UiActions = NoActions, tab: Int = 0, sheet: SheetKind? = null, connTab: Int = 0) {
        rule.setContent {
            CompositionLocalProvider(LocalNowOverride provides NOWMS, LocalEnterAnimations provides false) {
                HandsTheme { AppRoot(state, actions, initialTab = tab, initialSheet = sheet, initialConnTab = connTab) }
            }
        }
        rule.waitForIdle()
    }

    @Test fun homeOff() { show(st()); rule.onNodeWithText("Stopped").assertIsDisplayed(); rule.onNodeWithText("Control").assertIsDisplayed() }
    @Test fun homeOn() { show(st(running = true)); rule.onNodeWithText("Running").assertIsDisplayed(); rule.onNodeWithText("7").assertIsDisplayed() }
    @Test fun powerOrbTogglesServer() {
        var got: Boolean? = null
        show(st(), object : UiActions { override fun toggleServer(on: Boolean) { got = on } })
        rule.onNodeWithContentDescription("Stopped").performClick()
        assertEquals(true, got)
    }
    @Test fun remoteTab() { show(st(running = true, remote = true), connTab = 1); rule.onNodeWithText("Connected").assertIsDisplayed() }
    @Test fun activityList() { show(st(running = true), tab = 1); rule.onNodeWithText("tap_element").assertIsDisplayed() }
    @Test fun activityEmpty() { show(st(running = true).copy(events = emptyList()), tab = 1); rule.onNodeWithText("Waiting for the AI…").assertIsDisplayed() }
    @Test fun onboardingContinueDisabledWithoutAccessibility() {
        show(st(onboarding = true, a11y = false))
        rule.onNodeWithText("Continue").assertIsNotEnabled()
    }
    @Test fun onboardingContinueEnabled() {
        var done = false
        show(st(onboarding = true), object : UiActions { override fun finishOnboarding() { done = true } })
        rule.onNodeWithText("Continue").assertIsEnabled().performClick()
        assertEquals(true, done)
    }
    @Test fun connectSheet() { show(st(running = true, remote = true), sheet = SheetKind.Connect); rule.onNodeWithText("Claude Code").assertIsDisplayed() }
    @Test fun settingsSheet() { show(st(running = true), sheet = SheetKind.Settings); rule.onNodeWithText("Touch indicators").assertIsDisplayed() }
    @Test fun qrSheet() { show(st(running = true), sheet = SheetKind.Qr); rule.onNodeWithText("Scan to connect").assertIsDisplayed() }
    @Test fun noWifi() { show(st(running = true).copy(ip = null, localUrl = null)); rule.onNodeWithText("Not on Wi‑Fi").assertIsDisplayed() }
    @Test fun failedTunnel() {
        show(st(running = true, remote = true).copy(tunnel = TunnelState.Failed("boom", 4000), remoteUrl = null), connTab = 1)
        rule.onNodeWithText("Retry").assertIsDisplayed()
    }
}

@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.LEGACY)
@Config(sdk = [34], qualifiers = "ar-rSA-ldrtl-w360dp-h780dp-xxhdpi")
class ScreensSmokeArTest {
    @get:Rule val rule = createComposeRule()

    private fun show(state: UiState, tab: Int = 0, sheet: SheetKind? = null) {
        rule.setContent {
            CompositionLocalProvider(LocalNowOverride provides NOWMS, LocalEnterAnimations provides false) {
                HandsTheme { AppRoot(state, NoActions, initialTab = tab, initialSheet = sheet) }
            }
        }
        rule.waitForIdle()
    }

    @Test fun arabicHome() { show(st(running = true)); rule.onNodeWithText("يعمل").assertIsDisplayed(); rule.onNodeWithText("التحكم").assertIsDisplayed() }
    @Test fun arabicActivity() { show(st(running = true), tab = 1); rule.onNodeWithText("السجل").assertIsDisplayed() }
    @Test fun arabicSheets() { show(st(running = true), sheet = SheetKind.Settings); rule.onNodeWithText("مؤشرات اللمس").assertIsDisplayed() }
}
