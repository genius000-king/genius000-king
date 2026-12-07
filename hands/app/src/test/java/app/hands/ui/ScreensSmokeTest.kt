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
import androidx.compose.ui.test.performScrollTo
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

    private fun show(state: UiState, actions: UiActions = NoActions, sheet: SheetKind? = null, step: Int = -1, settings: Boolean = false) {
        rule.setContent {
            CompositionLocalProvider(LocalNowOverride provides NOWMS, LocalEnterAnimations provides false) {
                HandsTheme { AppRoot(state, actions, initialSheet = sheet, initialOnboardingStep = step, initialSettings = settings) }
            }
        }
        rule.waitForIdle()
    }

    @Test fun mainOffHasOnePrimaryAction() { show(st()); rule.onNodeWithText("Turn on").assertIsDisplayed(); rule.onNodeWithText("Give your AI hands on your phone").assertIsDisplayed() }
    @Test fun turnOnCallsToggle() {
        var got: Boolean? = null
        show(st(), object : UiActions { override fun toggleServer(on: Boolean) { got = on } })
        rule.onNodeWithText("Turn on").performClick()
        assertEquals(true, got)
    }
    @Test fun mainOnShowsTicketTickerAndStop() {
        show(st(running = true))
        rule.onNodeWithText("Your link").assertIsDisplayed()
        rule.onNodeWithText("tap_element", substring = true).assertIsDisplayed()
        rule.onNodeWithText("Pause").assertIsDisplayed()
        rule.onNodeWithText("Stop completely").assertIsDisplayed()
    }
    @Test fun settingsShowsKeyboardRowAndToggle() {
        show(st(running = true), settings = true)
        rule.onNodeWithText("Hands keyboard — instant typing").performScrollTo().assertIsDisplayed()
        rule.onNodeWithText("Stay on the Hands keyboard").performScrollTo().assertIsDisplayed()
    }
    @Test fun fullStopCallsToggle() {
        var got: Boolean? = null
        show(st(running = true), object : UiActions { override fun toggleServer(on: Boolean) { got = on } })
        rule.onNodeWithText("Stop completely").performClick()
        assertEquals(false, got)
    }
    @Test fun pauseAndResumeCallSetPaused() {
        val got = mutableListOf<Boolean>()
        val a = object : UiActions { override fun setPaused(on: Boolean) { got += on } }
        val paused = androidx.compose.runtime.mutableStateOf(false)
        rule.setContent { CompositionLocalProvider(LocalNowOverride provides NOWMS, LocalEnterAnimations provides false) { HandsTheme { AppRoot(st(running = true).copy(paused = paused.value), a) } } }
        rule.waitForIdle()
        rule.onNodeWithText("Pause").performClick()
        assertEquals(listOf(true), got)
        paused.value = true
        rule.waitForIdle()
        rule.onNodeWithText("Control paused").assertIsDisplayed()
        rule.onNodeWithText("Resume").performClick()
        assertEquals(listOf(true, false), got)
    }
    @Test fun ticketIsMaskedAndTappingItCopiesTheFullUrl() {
        var copied: String? = null
        show(st(running = true), object : UiActions { override fun copy(text: String) { copied = text } })
        rule.onNodeWithText("http://192.168.1.23:8765\n/mcp/k3J9…6MoE").assertIsDisplayed()
        rule.onNodeWithText("Tap to copy").performClick()
        assertEquals("http://192.168.1.23:8765/mcp/$T", copied)
        rule.onNodeWithText("Copied").assertIsDisplayed()
    }
    @Test fun segmentedRemoteStartsTunnel() {
        var got: Boolean? = null
        show(st(running = true), object : UiActions { override fun setRemote(on: Boolean) { got = on } })
        rule.onNodeWithText("Anywhere").performClick()
        assertEquals(true, got)
    }
    @Test fun remoteShowsHttpsLink() { show(st(running = true, remote = true)); rule.onNodeWithText("https://abc.lhr.life\n/mcp/k3J9…6MoE").assertIsDisplayed() }
    @Test fun remoteConnecting() { show(st(running = true, remote = true).copy(tunnel = TunnelState.Connecting(), remoteUrl = null)); rule.onNodeWithText("Preparing your link…").assertIsDisplayed() }
    @Test fun failedTunnelRetriesOnTap() {
        var retried = false
        show(st(running = true, remote = true).copy(tunnel = TunnelState.Failed("boom", 4000), remoteUrl = null), object : UiActions { override fun retryTunnel() { retried = true } })
        rule.onNodeWithText("Couldn’t connect — tap to retry").performClick()
        assertEquals(true, retried)
    }
    @Test fun tickerEmpty() { show(st(running = true).copy(events = emptyList())); rule.onNodeWithText("Waiting for the AI…").assertIsDisplayed() }
    @Test fun noWifi() { show(st(running = true).copy(ip = null, localUrl = null)); rule.onNodeWithText("Not on Wi‑Fi").assertIsDisplayed() }
    @Test fun logSheetShowsRecordControl() { show(st(running = true), sheet = SheetKind.Log); rule.onNodeWithText("Start recording").assertIsDisplayed() }
    @Test fun connectSheet() { show(st(running = true, remote = true), sheet = SheetKind.Connect); rule.onNodeWithText("Claude Code").assertIsDisplayed() }

    @Test fun settingsScreenGroupsAndAdvancedCollapsed() {
        show(st(running = true), settings = true)
        rule.onNodeWithText("Touch indicators").assertIsDisplayed()
        rule.onNodeWithText("Advanced").performScrollTo().assertIsDisplayed()
        rule.onNodeWithText("Port").assertDoesNotExist()
        rule.onNodeWithText("Advanced").performClick()
        rule.onNodeWithText("Port").performScrollTo().assertIsDisplayed()
    }
    @Test fun settingsNewLinkAsksForConfirmation() {
        var regen = false
        show(st(running = true), object : UiActions { override fun regenerateToken() { regen = true } }, settings = true)
        rule.onNodeWithText("New link").performClick()
        assertEquals(false, regen)
        rule.onNodeWithText("Create new link").performClick()
        assertEquals(true, regen)
    }
    @Test fun settingsMissingPermissionOpensSystemScreen() {
        var k: PermKind? = null
        show(st(running = true), object : UiActions { override fun grant(kind: PermKind) { k = kind } }, settings = true)
        rule.onNodeWithText("Battery").performScrollTo().performClick()
        assertEquals(PermKind.Battery, k)
    }

    @Test fun onboardingStartsAtFirstMissingPermission() { show(st(onboarding = true, a11y = false)); rule.onNodeWithText("Accessibility").assertIsDisplayed(); rule.onNodeWithText("Allow").assertIsEnabled() }
    @Test fun onboardingOptionalStepCanBeSkipped() { show(st(onboarding = true), step = 1); rule.onNodeWithText("Skip").performClick(); rule.onNodeWithText("Battery").assertIsDisplayed() }
    @Test fun onboardingGrantCallsAction() {
        var k: PermKind? = null
        show(st(onboarding = true, a11y = false), object : UiActions { override fun grant(kind: PermKind) { k = kind } })
        rule.onNodeWithText("Allow").performClick()
        assertEquals(PermKind.Accessibility, k)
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

    @Test fun arabicOff() { show { AppRoot(st(), NoActions) }; rule.onNodeWithText("تشغيل").assertIsDisplayed(); rule.onNodeWithText("أعطِ الذكاء الاصطناعي يدين على جوالك").assertIsDisplayed() }
    @Test fun arabicOn() { show { AppRoot(st(running = true), NoActions) }; rule.onNodeWithText("رابطك").assertIsDisplayed(); rule.onNodeWithText("إيقاف مؤقت").assertIsDisplayed(); rule.onNodeWithText("إيقاف كامل").assertIsDisplayed() }
    @Test fun arabicDurationsAndTimesUseLatinDigits() {
        show { AppRoot(st(running = true), NoActions, initialSheet = SheetKind.Log) }
        rule.onNodeWithText("0.6 ث").assertIsDisplayed()
        rule.onNodeWithText("قبل 9 ث").assertIsDisplayed()
    }
    @Test fun arabicSettings() { show { AppRoot(st(running = true), NoActions, initialSettings = true) }; rule.onNodeWithText("مؤشرات اللمس").assertIsDisplayed() }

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
