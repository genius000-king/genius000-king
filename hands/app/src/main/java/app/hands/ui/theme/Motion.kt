package app.hands.ui.theme

import android.content.Context
import android.provider.Settings
import androidx.compose.animation.core.FiniteAnimationSpec
import androidx.compose.animation.core.snap
import androidx.compose.animation.core.spring
import androidx.compose.animation.core.tween
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.compositionLocalOf
import androidx.compose.runtime.remember
import androidx.compose.ui.platform.LocalContext

/**
 * Motion switch. When the user turned system animations off
 * (`ANIMATOR_DURATION_SCALE == 0`) durations are zero and infinite loops stop.
 */
val LocalMotionEnabled = compositionLocalOf { true }

fun animationsEnabled(context: Context): Boolean = try {
    Settings.Global.getFloat(context.contentResolver, Settings.Global.ANIMATOR_DURATION_SCALE, 1f) != 0f
} catch (_: Throwable) {
    true
}

@Composable
fun ProvideMotion(content: @Composable () -> Unit) {
    val ctx = LocalContext.current
    val enabled = remember { animationsEnabled(ctx) }
    CompositionLocalProvider(LocalMotionEnabled provides enabled, content = content)
}

/** Default spring: dampingRatio 0.82, stiffness 380 (SPEC §7). */
@Composable
fun <T> handsSpring(): FiniteAnimationSpec<T> =
    if (LocalMotionEnabled.current) spring(dampingRatio = 0.82f, stiffness = 380f) else snap()

@Composable
fun <T> handsTween(durationMs: Int, delayMs: Int = 0): FiniteAnimationSpec<T> =
    if (LocalMotionEnabled.current) tween(durationMs, delayMs) else snap()

object Motion {
    const val SPRING_DAMPING = 0.82f
    const val SPRING_STIFFNESS = 380f
    const val STAGGER_MS = 45
    const val PRESS_SCALE = 0.96f
}
