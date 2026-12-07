package app.hands.ui.components

import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.requiredSize
import androidx.compose.foundation.layout.size
import androidx.compose.runtime.Composable
import androidx.compose.runtime.State
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import app.hands.ui.theme.HandsColors
import app.hands.ui.theme.LocalMotionEnabled

@Composable
private fun phase(ms: Int, reverse: Boolean, still: Boolean = false): State<Float> {
    if (!LocalMotionEnabled.current || still) return remember { mutableFloatStateOf(0.35f) }
    return rememberInfiniteTransition(label = "mark").animateFloat(
        0f, 1f,
        infiniteRepeatable(tween(ms, easing = if (reverse) FastOutSlowInEasing else LinearEasing), if (reverse) RepeatMode.Reverse else RepeatMode.Restart),
        label = "markPhase",
    )
}

/**
 * The launcher icon's touch mark (dot + two hairline ripples). [emit] 0 = ripples rest and slowly breathe,
 * 1 = ripples emanate continuously. [size] is the diameter of the outer resting ripple. All animation values are
 * read inside the draw lambda.
 */
@Composable
fun TouchMark(size: Dp, emit: () -> Float, modifier: Modifier = Modifier, still: Boolean = false) {
    val breathe = phase(3600, true, still)
    val ripple = phase(2800, false, still)
    Box(modifier.size(size)) {
        Canvas(Modifier.requiredSize(size * 3)) {
            val c = Offset(this.size.width / 2, this.size.height / 2)
            val k = size.toPx() / 62f
            val e = emit().coerceIn(0f, 1f)
            val b = breathe.value
            val pill = HandsColors.pill
            drawCircle(
                Brush.radialGradient(listOf(Color(0xFF6C8CFF).copy(alpha = 0.20f + 0.10f * e), Color.Transparent), c, 50f * k),
                50f * k, c,
            )
            for (i in 0..1) {
                val rest = (20f + 11f * i) * (1f + 0.04f * b) * k
                val restA = (0.58f - 0.36f * i) * (0.8f + 0.2f * b)
                val t = (ripple.value + 0.5f * i) % 1f
                val emitR = (13f + 24f * t) * k
                val emitA = 0.62f * (1f - t) * (1f - t) * minOf(1f, t * 8f + 0.2f)
                val r = rest + (emitR - rest) * e
                val a = restA + (emitA - restA) * e
                drawCircle(pill.copy(alpha = a), r, c, style = Stroke((if (i == 0) 1.2.dp else 0.9.dp).toPx()))
            }
            drawCircle(Brush.radialGradient(listOf(pill.copy(alpha = 0.22f), Color.Transparent), c, 16f * k), 16f * k, c)
            drawCircle(pill, 8f * k, c)
        }
    }
}
