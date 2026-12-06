package app.hands.ui

import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.ui.test.assertIsDisplayed

import androidx.compose.ui.test.assertIsEnabled
import androidx.compose.ui.test.assertIsNotEnabled
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.getBoundsInRoot
import androidx.compose.ui.test.assertCountEquals
import androidx.compose.ui.test.onAllNodesWithText
import app.hands.ui.components.PillSegmented
import androidx.compose.ui.Modifier
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.ui.test.assertIsNotDisplayed
import org.junit.Assert.assertTrue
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

    private fun show(state: UiState, actions: UiActions = NoActions, sheet: SheetKind? = null, step: Int = -1) {
        rule.setContent {
            CompositionLocalProvider(LocalNowOverride provides NOWMS, LocalEnterAnimations provides false) {
                HandsTheme { AppRoot(state, actions, initialSheet = sheet, initialOnboardingStep = step) }
            }
        }
        rule.waitForIdle()
    }

    @Test fun mainOff() { show(st()); rule.onNodeWithText("Off — tap to start").assertIsDisplayed(); rule.onNodeWithText("Copy link").assertIsDisplayed() }
    @Test fun mainOn() { show(st(running = true)); rule.onNodeWithText("Running").assertIsDisplayed(); rule.onNodeWithText("tap_element").assertIsDisplayed() }
    @Test fun linkIsMaskedAndCopyCopiesFullUrl() {
        var copied: String? = null
        show(st(running = true), object : UiActions { override fun copy(text: String) { copied = text } })
        rule.onNodeWithText("http://192.168.1.23:8765\n/mcp/k3J9…6MoE").assertIsDisplayed()
        rule.onNodeWithText("Copy link").performClick()
        assertEquals("http://192.168.1.23:8765/mcp/$T", copied)
    }
    @Test fun powerOrbTogglesServer() {
        var got: Boolean? = null
        show(st(), object : UiActions { override fun toggleServer(on: Boolean) { got = on } })
        rule.onNodeWithContentDescription("Start Hands").performClick()
        assertEquals(true, got)
    }
    @Test fun remoteToggleCallsAction() {
        var got: Boolean? = null
        show(st(running = true), object : UiActions { override fun setRemote(on: Boolean) { got = on } })
        rule.onNodeWithContentDescription("Access from anywhere").performClick()
        assertEquals(true, got)
    }
    @Test fun remoteShowsHttpsLink() { show(st(running = true, remote = true)); rule.onNodeWithText("https://abc.lhr.life\n/mcp/k3J9…6MoE").assertIsDisplayed() }
    @Test fun liveEmpty() { show(st(running = true).copy(events = emptyList())); rule.onNodeWithText("Waiting for the AI…").assertIsDisplayed() }
    @Test fun logSheetShowsRowsAndRecord() { show(st(running = true), sheet = SheetKind.Log); rule.onNodeWithText("Start recording").assertIsDisplayed() }
    @Test fun onboardingStartsAtFirstMissingPermission() { show(st(onboarding = true, a11y = false)); rule.onNodeWithText("Accessibility").assertIsDisplayed(); rule.onNodeWithText("Allow").assertIsEnabled() }
    @Test fun onboardingOptionalStepCanBeSkipped() { show(st(onboarding = true), step = 1); rule.onNodeWithText("Skip").performClick(); rule.onNodeWithText("Battery").assertIsDisplayed() }
    @Test fun onboardingGrantCallsAction() {
        var k: PermKind? = null
        show(st(onboarding = true, a11y = false), object : UiActions { override fun grant(kind: PermKind) { k = kind } })
        rule.onNodeWithText("Allow").performClick()
        assertEquals(PermKind.Accessibility, k)
    }
    @Test fun connectSheet() { show(st(running = true, remote = true), sheet = SheetKind.Connect); rule.onNodeWithText("Claude Code").assertIsDisplayed() }
    @Test fun settingsSheet() { show(st(running = true), sheet = SheetKind.Settings); rule.onNodeWithText("Touch indicators").assertIsDisplayed(); rule.onNodeWithText("Advanced").assertIsDisplayed() }
    @Test fun noWifi() { show(st(running = true).copy(ip = null, localUrl = null)); rule.onNodeWithText("Not on Wi‑Fi").assertIsDisplayed() }
    @Test fun failedTunnel() {
        show(st(running = true, remote = true).copy(tunnel = TunnelState.Failed("boom", 4000), remoteUrl = null))
        rule.onNodeWithText("Retry").assertIsDisplayed()
    }
}

@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.LEGACY)
@Config(sdk = [34], qualifiers = "ar-rSA-ldrtl-w360dp-h780dp-xxhdpi")
class ScreensSmokeArTest {
    @get:Rule val rule = createComposeRule()

    private fun show(content: @androidx.compose.runtime.Composable () -> Unit) {
        rule.setContent {
            CompositionLocalProvider(LocalNowOverride provides NOWMS, LocalEnterAnimations provides false) { HandsTheme { content() } }
        }
        rule.waitForIdle()
    }

    @Test fun arabicMain() { show { AppRoot(st(running = true), NoActions) }; rule.onNodeWithText("يعمل").assertIsDisplayed(); rule.onNodeWithText("انسخ الرابط").assertIsDisplayed() }
    @Test fun arabicDurationsAndTimesUseLatinDigits() {
        show { AppRoot(st(running = true), NoActions, initialSheet = SheetKind.Log) }
        rule.onNodeWithText("0.6 ث").assertIsDisplayed()
        rule.onAllNodesWithText("قبل 9 ث")[0].assertIsDisplayed()
    }
    @Test fun arabicSheets() { show { AppRoot(st(running = true), NoActions, initialSheet = SheetKind.Settings) }; rule.onNodeWithText("مؤشرات اللمس").assertIsDisplayed() }

    @Test fun segmentedShowsEveryLabelInRtlForBothSelections() {
        val sel = mutableIntStateOf(1)
        show { PillSegmented(listOf("التحكم", "السجل"), sel.intValue, { sel.intValue = it }, fill = true, modifier = Modifier.fillMaxWidth()) }
        for (i in 1 downTo 0) {
            sel.intValue = i; rule.waitForIdle()
            val a = rule.onNodeWithText("التحكم").assertIsDisplayed().getBoundsInRoot()
            val b = rule.onNodeWithText("السجل").assertIsDisplayed().getBoundsInRoot()
            assertTrue("first option sits at the start (right) in RTL", a.left > b.left)
            assertTrue("labels must not overlap", a.left >= b.right)
        }
    }
}
