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

@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(sdk = [34], qualifiers = EN)
class ScreensEnTest : ScreensBase() {
    @Test fun onboarding() = rule.shot("en/onboarding.png") {
        AppRoot(baseState().copy(showOnboarding = true, perms = Perms(accessibility = true)), NoActions)
    }
    @Test fun homeOff() = rule.shot("en/home_off.png") { AppRoot(baseState(), NoActions) }
    @Test fun homeOn() = rule.shot("en/home_on.png") { AppRoot(runningState(), NoActions) }
    @Test fun homeRemote() = rule.shot("en/home_remote.png") { AppRoot(runningState(remote = true), NoActions, initialConnTab = 1) }
    @Test fun activity() = rule.shot("en/activity.png") { AppRoot(runningState(), NoActions, initialTab = 1) }
    @Test fun activityEmpty() = rule.shot("en/activity_empty.png") { AppRoot(runningState().copy(events = emptyList()), NoActions, initialTab = 1) }
    @Test fun activityRecording() = rule.shot("en/activity_recording.png") {
        AppRoot(runningState().copy(recording = ScreenRecorder.State.Recording(android.os.SystemClock.elapsedRealtime() - 83_000, "x.mp4")), NoActions, initialTab = 1)
    }
    @Test fun connectSheet() = rule.shot("en/connect_sheet.png") { AppRoot(runningState(remote = true), NoActions, initialSheet = SheetKind.Connect) }
    @Test fun settingsSheet() = rule.shot("en/settings_sheet.png") { AppRoot(runningState(), NoActions, initialSheet = SheetKind.Settings) }
    @Test fun qrSheet() = rule.shot("en/qr_sheet.png") { AppRoot(runningState(), NoActions, initialSheet = SheetKind.Qr) }
    @Test fun tunnelFailed() = rule.shot("en/home_tunnel_failed.png") {
        AppRoot(runningState(remote = true).copy(tunnel = TunnelState.Failed("Connection refused", 8000), remoteUrl = null), NoActions, initialConnTab = 1)
    }
    @Test fun noWifi() = rule.shot("en/home_no_wifi.png") { AppRoot(runningState().copy(ip = null, localUrl = null), NoActions) }
}

@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(sdk = [34], qualifiers = AR)
class ScreensArTest : ScreensBase() {
    @Test fun onboarding() = rule.shot("ar/onboarding.png") {
        AppRoot(baseState().copy(showOnboarding = true, perms = Perms(accessibility = true)), NoActions)
    }
    @Test fun homeOff() = rule.shot("ar/home_off.png") { AppRoot(baseState(), NoActions) }
    @Test fun homeOn() = rule.shot("ar/home_on.png") { AppRoot(runningState(), NoActions) }
    @Test fun homeRemote() = rule.shot("ar/home_remote.png") { AppRoot(runningState(remote = true), NoActions, initialConnTab = 1) }
    @Test fun activity() = rule.shot("ar/activity.png") { AppRoot(runningState(), NoActions, initialTab = 1) }
    @Test fun connectSheet() = rule.shot("ar/connect_sheet.png") { AppRoot(runningState(remote = true), NoActions, initialSheet = SheetKind.Connect) }
    @Test fun settingsSheet() = rule.shot("ar/settings_sheet.png") { AppRoot(runningState(), NoActions, initialSheet = SheetKind.Settings) }
}
