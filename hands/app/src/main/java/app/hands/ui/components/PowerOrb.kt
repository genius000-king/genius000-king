package app.hands.ui.components

import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.spring
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.size
import androidx.compose.material3.Icon
import androidx.compose.runtime.Composable
import androidx.compose.runtime.State
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.lerp
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import app.hands.ui.theme.HandsColors
import app.hands.ui.theme.LocalMotionEnabled

@Composable
private fun loop(durationMs: Int, reverse: Boolean, from: Float = 0f, to: Float = 1f, easing: androidx.compose.animation.core.Easing = LinearEasing): State<Float> {
    if (!LocalMotionEnabled.current) return remember { mutableFloatStateOf(from) }
    return rememberInfiniteTransition(label = "orb").animateFloat(
        from, to, infiniteRepeatable(tween(durationMs, easing = easing), if (reverse) RepeatMode.Reverse else RepeatMode.Restart), label = "orbLoop",
    )
}

/**
 * 200dp power button. Off: dim outline. On: off-white core with breathing glow (2.8 s, scale 1 -> 1.04)
 * and two slowly expanding concentric rings. Toggling morphs through a springy progress value.
 */
@Composable
fun PowerOrb(on: Boolean, busy: Boolean, onToggle: () -> Unit, contentDescription: String, modifier: Modifier = Modifier) {
    val progress by animateFloatAsState(if (on) 1f else 0f, spring(0.62f, 260f), label = "orbOn")
    val breathe = loop(2800, true, 0f, 1f, FastOutSlowInEasing)
    val ringA = loop(6000, false)
    val spin = loop(1300, false)
    Box(
        modifier
            .size(250.dp)
            .semantics { this.contentDescription = contentDescription }
            .pressable(haptic = true, onClick = onToggle),
        contentAlignment = Alignment.Center,
    ) {
        Canvas(Modifier.size(250.dp)) {
            val p = progress
            val c = Offset(size.width / 2, size.height / 2)
            val base = 100.dp.toPx()
            val pc = p.coerceIn(0f, 1.2f)
            val on01 = p.coerceIn(0f, 1f)
            val b = breathe.value

            // glow
            if (on01 > 0.01f) {
                val gr = base * (1.35f + 0.08f * b)
                drawCircle(
                    Brush.radialGradient(
                        listOf(HandsColors.pill.copy(alpha = 0.20f * on01 * (0.65f + 0.35f * b)), HandsColors.glowCool.copy(alpha = 0.10f * on01), Color.Transparent),
                        c, gr,
                    ),
                    gr, c,
                )
            }
            // expanding rings
            if (on01 > 0.01f) for (k in 0..1) {
                val t = (ringA.value + k * 0.5f) % 1f
                val r = base * (1.0f + 0.32f * t)
                drawCircle(HandsColors.pill.copy(alpha = 0.20f * (1f - t) * on01), r, c, style = Stroke(1.5.dp.toPx()))
            }
            // outline
            drawCircle(lerp(HandsColors.strokeStrong, HandsColors.pill.copy(alpha = 0.28f), on01), base, c, style = Stroke(1.5.dp.toPx()))
            // body: dark glassy disc fading into an off-white core
            val discR = base - 10.dp.toPx()
            drawCircle(Brush.radialGradient(listOf(Color(0xFF202022), Color(0xFF131314)), c, discR), discR, c)
            val coreR = discR * (0.62f + 0.18f * pc.coerceAtMost(1.15f)) * (1f + 0.04f * b * on01)
            drawCircle(
                Brush.radialGradient(
                    listOf(lerp(Color(0xFF1B1B1D), Color(0xFFF6F4EE), on01), lerp(Color(0xFF161617), HandsColors.pill, on01)),
                    c, coreR,
                ),
                coreR, c,
            )
            // busy sweep
            if (busy) {
                drawArc(
                    HandsColors.pill.copy(alpha = 0.8f), spin.value * 360f, 70f, false,
                    topLeft = Offset(c.x - base, c.y - base), size = androidx.compose.ui.geometry.Size(base * 2, base * 2),
                    style = Stroke(3.dp.toPx(), cap = StrokeCap.Round),
                )
            }
        }
        Icon(
            HandsIcons.Power, null,
            tint = lerp(HandsColors.textTertiary, HandsColors.onPill, progress.coerceIn(0f, 1f)),
            modifier = Modifier.size(60.dp),
        )
    }
}
