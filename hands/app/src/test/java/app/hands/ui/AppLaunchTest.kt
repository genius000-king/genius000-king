package app.hands.ui

import androidx.test.core.app.ActivityScenario
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.Shadows
import org.robolectric.annotation.Config

/** Cold-starts the real Application + MainActivity (no fakes): catches crashes on launch. */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [34])
class AppLaunchTest {
    @Test fun mainActivityStartsAndRendersWithoutCrashing() {
        org.robolectric.shadows.ShadowEnvironment.addExternalDir("/tmp/claude-0/s/631018170820/scratchpad/sd")
        org.robolectric.shadows.ShadowEnvironment.setExternalStorageState(android.os.Environment.MEDIA_MOUNTED)
        val ctx = androidx.test.core.app.ApplicationProvider.getApplicationContext<android.content.Context>()
        android.provider.Settings.Global.putFloat(ctx.contentResolver, android.provider.Settings.Global.ANIMATOR_DURATION_SCALE, 0f)
        ActivityScenario.launch(MainActivity::class.java).use { sc ->
            sc.onActivity { Shadows.shadowOf(android.os.Looper.getMainLooper()).idleFor(java.time.Duration.ofSeconds(3)) }
            sc.moveToState(androidx.lifecycle.Lifecycle.State.RESUMED)
        }
    }
}
