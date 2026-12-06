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

@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(sdk = [34], qualifiers = EN)
class ScreensEnTest : ScreensBase() {
    @Test fun onboardingStep1() = rule.shot("en/onboarding_step1.png") { AppRoot(baseState().copy(showOnboarding = true, perms = Perms()), NoActions) }
    @Test fun mainOff() = rule.shot("en/main_off.png") { AppRoot(baseState(), NoActions) }
    @Test fun mainOn() = rule.shot("en/main_on.png") { AppRoot(runningState(), NoActions) }
    @Test fun mainOnRemote() = rule.shot("en/main_on_remote.png") { AppRoot(runningState(remote = true), NoActions) }
    @Test fun mainEmpty() = rule.shot("en/main_empty.png") { AppRoot(runningState().copy(events = emptyList()), NoActions) }
    @Test fun logSheet() = rule.shot("en/log_sheet.png") { AppRoot(runningState(), NoActions, initialSheet = SheetKind.Log) }
    @Test fun logRecording() = rule.shot("en/log_recording.png") { AppRoot(runningState().copy(recording = RECORDING), NoActions, initialSheet = SheetKind.Log) }
    @Test fun connectSheet() = rule.shot("en/connect_sheet.png") { AppRoot(runningState(remote = true), NoActions, initialSheet = SheetKind.Connect) }
    @Test fun settingsSheet() = rule.shot("en/settings_sheet.png") { AppRoot(runningState(), NoActions, initialSheet = SheetKind.Settings) }
    @Test fun tunnelFailed() = rule.shot("en/main_tunnel_failed.png") {
        AppRoot(runningState(remote = true).copy(tunnel = TunnelState.Failed("Connection refused", 8000), remoteUrl = null), NoActions)
    }
}

@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(sdk = [34], qualifiers = AR)
class ScreensArTest : ScreensBase() {
    @Test fun onboardingStep1() = rule.shot("ar/onboarding_step1.png") { AppRoot(baseState().copy(showOnboarding = true, perms = Perms()), NoActions) }
    @Test fun onboardingStep1Granted() = rule.shot("ar/onboarding_step1_granted.png", settleMs = 800) {
        AppRoot(baseState().copy(showOnboarding = true, perms = Perms(accessibility = true)), NoActions, initialOnboardingStep = 0)
    }
    @Test fun onboardingStep2() = rule.shot("ar/onboarding_step2.png") { AppRoot(baseState().copy(showOnboarding = true, perms = Perms(accessibility = true)), NoActions, initialOnboardingStep = 1) }
    @Test fun onboardingDone() = rule.shot("ar/onboarding_done.png") {
        AppRoot(baseState().copy(showOnboarding = true, perms = Perms(true, true, true, true)), NoActions, initialOnboardingStep = 4)
    }
    @Test fun mainOff() = rule.shot("ar/main_off.png") { AppRoot(baseState(), NoActions) }
    @Test fun mainOn() = rule.shot("ar/main_on.png") { AppRoot(runningState(), NoActions) }
    @Test fun mainOnRemote() = rule.shot("ar/main_on_remote.png") { AppRoot(runningState(remote = true), NoActions) }
    @Test fun logSheet() = rule.shot("ar/log_sheet.png") { AppRoot(runningState(), NoActions, initialSheet = SheetKind.Log) }
    @Test fun logRecording() = rule.shot("ar/log_recording.png") { AppRoot(runningState().copy(recording = RECORDING), NoActions, initialSheet = SheetKind.Log) }
    @Test fun connectSheet() = rule.shot("ar/connect_sheet.png") { AppRoot(runningState(remote = true), NoActions, initialSheet = SheetKind.Connect) }
    @Test fun settingsSheet() = rule.shot("ar/settings_sheet.png") { AppRoot(runningState(), NoActions, initialSheet = SheetKind.Settings) }
}

@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(sdk = [34], qualifiers = AR)
class SegmentedArPixelTest : SegmentedPixelBase()

@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(sdk = [34], qualifiers = EN)
class SegmentedEnPixelTest : SegmentedPixelBase()
