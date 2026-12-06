package app.hands.ui.components

import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.spring
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsPressedAsState
import kotlinx.coroutines.delay
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.composed
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.hapticfeedback.HapticFeedbackType
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalHapticFeedback
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.unit.dp
import app.hands.ui.theme.LocalMotionEnabled
import app.hands.ui.theme.Motion
import androidx.compose.runtime.compositionLocalOf

/**
 * Clickable that scales to 0.96 with a spring while pressed. The scale is applied in
 * graphicsLayer so no recomposition happens per frame.
 */
fun Modifier.pressable(
    enabled: Boolean = true,
    haptic: Boolean = false,
    role: Role? = Role.Button,
    onClick: () -> Unit,
): Modifier = composed {
    val source = remember { MutableInteractionSource() }
    val pressed by source.collectIsPressedAsState()
    val motion = LocalMotionEnabled.current
    val scale by animateFloatAsState(
        targetValue = if (pressed && motion) Motion.PRESS_SCALE else 1f,
        animationSpec = spring(Motion.SPRING_DAMPING, Motion.SPRING_STIFFNESS),
        label = "press",
    )
    val feedback = LocalHapticFeedback.current
    this
        .graphicsLayer { scaleX = scale; scaleY = scale }
        .clickable(
            interactionSource = source,
            indication = null,
            enabled = enabled,
            role = role,
            onClick = {
                if (haptic) feedback.performHapticFeedback(HapticFeedbackType.TextHandleMove)
                onClick()
            },
        )
}

/** Set false (e.g. in screenshot tests) to render final frames of enter animations immediately. */
val LocalEnterAnimations = compositionLocalOf { true }

/** Enter: fade + 12dp rise + scale 0.98 -> 1, staggered 45 ms per index (SPEC §7). */
fun Modifier.enter(index: Int = 0): Modifier = composed {
    val motion = LocalMotionEnabled.current && LocalEnterAnimations.current
    val p = remember { Animatable(if (motion) 0f else 1f) }
    LaunchedEffect(Unit) {
        if (motion) {
            delay((index * Motion.STAGGER_MS).toLong())
            p.animateTo(1f, spring(Motion.SPRING_DAMPING, Motion.SPRING_STIFFNESS))
        }
    }
    val rise = with(LocalDensity.current) { 12.dp.toPx() }
    this.graphicsLayer {
        val v = p.value
        alpha = v.coerceIn(0f, 1f)
        translationY = (1f - v) * rise
        val s = 0.98f + 0.02f * v
        scaleX = s
        scaleY = s
    }
}
