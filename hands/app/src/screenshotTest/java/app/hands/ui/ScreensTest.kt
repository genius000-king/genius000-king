package app.hands.ui

import androidx.compose.ui.test.junit4.createComposeRule
import app.hands.device.ScreenRecorder
import app.hands.tunnel.TunnelState
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode

private const val EN = "w360dp-h780dp-xxhdpi"
private const val AR = "ar-rSA-ldrtl-w360dp-h780dp-xxhdpi"

abstract class ScreensBase {
    @get:Rule val rule = createComposeRule()
}

private val RECORDING = ScreenRecorder.State.Recording(android.os.SystemClock.elapsedRealtime() - 83_000, "x.mp4")

private fun connecting() = runningState(remote = true).copy(tunnel = TunnelState.Connecting(), remoteUrl = null)

@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(sdk = [34], qualifiers = EN)
class ScreensEnTest : ScreensBase() {
    @Test fun onboardingStep1() = rule.shot("en/onboarding_step1.png") { AppRoot(baseState().copy(showOnboarding = true, perms = Perms()), NoActions) }
    @Test fun mainOff() = rule.shot("en/main_off.png") { AppRoot(baseState(), NoActions) }
    @Test fun mainOnLocal() = rule.shot("en/main_on_local.png") { AppRoot(runningState(), NoActions) }
    @Test fun mainOnRemote() = rule.shot("en/main_on_remote.png") { AppRoot(runningState(remote = true), NoActions) }
    @Test fun mainOnEmpty() = rule.shot("en/main_on_empty.png") { AppRoot(runningState().copy(events = emptyList()), NoActions) }
    @Test fun mainFailed() = rule.shot("en/main_on_remote_failed.png") {
        AppRoot(runningState(remote = true).copy(tunnel = TunnelState.Failed("Connection refused", 8000), remoteUrl = null), NoActions)
    }
    @Test fun logSheet() = rule.shot("en/log_sheet.png") { AppRoot(runningState(), NoActions, initialSheet = SheetKind.Log) }
    @Test fun connectSheet() = rule.shot("en/connect_sheet.png") { AppRoot(runningState(remote = true), NoActions, initialSheet = SheetKind.Connect) }
    @Test fun settings() = rule.shot("en/settings.png") { AppRoot(runningState(), NoActions, initialSettings = true) }
}

@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(sdk = [34], qualifiers = AR)
class ScreensArTest : ScreensBase() {
    @Test fun onboardingStep1() = rule.shot("ar/onboarding_step1.png") { AppRoot(baseState().copy(showOnboarding = true, perms = Perms()), NoActions) }
    @Test fun onboardingStep1Granted() = rule.shot("ar/onboarding_step1_granted.png", settleMs = 800) {
        AppRoot(baseState().copy(showOnboarding = true, perms = Perms(accessibility = true)), NoActions, initialOnboardingStep = 0)
    }
    @Test fun onboardingKeyboard() = rule.shot("ar/onboarding_keyboard.png") {
        AppRoot(baseState().copy(showOnboarding = true, perms = Perms(true, true, true, true, false)), NoActions, initialOnboardingStep = 4)
    }
    @Test fun onboardingDone() = rule.shot("ar/onboarding_done.png") {
        AppRoot(baseState().copy(showOnboarding = true, perms = Perms(true, true, true, true, true)), NoActions, initialOnboardingStep = 5)
    }
    @Test fun mainOff() = rule.shot("ar/main_off.png") { AppRoot(baseState(), NoActions) }
    @Test fun mainOnLocal() = rule.shot("ar/main_on_local.png") { AppRoot(runningState(), NoActions) }
    @Test fun mainOnRemote() = rule.shot("ar/main_on_remote.png") { AppRoot(runningState(remote = true), NoActions) }
    @Test fun mainOnRemoteConnecting() = rule.shot("ar/main_on_remote_connecting.png") { AppRoot(connecting(), NoActions) }
    @Test fun mainOnCopied() = rule.shot("ar/main_on_copied.png", settleMs = 600) { AppRoot(runningState(), NoActions, initialCopied = true) }
    @Test fun logSheet() = rule.shot("ar/log_sheet.png") { AppRoot(runningState(), NoActions, initialSheet = SheetKind.Log) }
    @Test fun logRecording() = rule.shot("ar/log_recording.png") { AppRoot(runningState().copy(recording = RECORDING), NoActions, initialSheet = SheetKind.Log) }
    @Test fun connectSheet() = rule.shot("ar/connect_sheet.png") { AppRoot(runningState(remote = true), NoActions, initialSheet = SheetKind.Connect) }
    @Test fun mainPaused() = rule.shot("ar/main_paused.png") { AppRoot(runningState().copy(paused = true), NoActions) }
    @Test fun settings() = rule.shot("ar/settings.png") { AppRoot(runningState(), NoActions, initialSettings = true) }
    @Test fun settingsAdvanced() = rule.shot("ar/settings_advanced_open.png") { AppRoot(runningState(), NoActions, initialSettings = true, initialAdvancedOpen = true) }
}

@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(sdk = [34], qualifiers = AR)
class SegmentedArPixelTest : SegmentedPixelBase()

@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(sdk = [34], qualifiers = EN)
class SegmentedEnPixelTest : SegmentedPixelBase()
