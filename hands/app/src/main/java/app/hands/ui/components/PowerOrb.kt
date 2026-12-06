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
import androidx.compose.foundation.layout.requiredSize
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
 * 150dp power button. Off: dark glass disc, hairline rim, dim icon. On: softly glowing off-white core with a thin
 * luminous rim, breathing glow (2.8 s, scale 1 -> 1.04) and two faint expanding rings. Toggling morphs through a
 * springy progress value; every animated value is read inside the draw lambda (no recomposition per frame).
 */
@Composable
fun PowerOrb(on: Boolean, busy: Boolean, onToggle: () -> Unit, contentDescription: String, modifier: Modifier = Modifier) {
    val progress by animateFloatAsState(if (on) 1f else 0f, spring(0.62f, 260f), label = "orbOn")
    val breathe = loop(2800, true, 0f, 1f, FastOutSlowInEasing)
    val ringA = loop(5600, false)
    val spin = loop(1300, false)
    Box(
        modifier
            .size(166.dp)
            .semantics { this.contentDescription = contentDescription }
            .pressable(haptic = true, onClick = onToggle),
        contentAlignment = Alignment.Center,
    ) {
        Canvas(Modifier.requiredSize(230.dp)) {
            val on01 = progress.coerceIn(0f, 1f)
            val b = breathe.value
            val c = Offset(size.width / 2, size.height / 2)
            val r = 75.dp.toPx() * (1f + 0.04f * b * on01)
            val hair = 1.dp.toPx()

            // soft halo behind the disc
            if (on01 > 0.01f) {
                val gr = r * 1.75f
                drawCircle(
                    Brush.radialGradient(
                        0f to HandsColors.pill.copy(alpha = 0.24f * on01 * (0.7f + 0.3f * b)),
                        0.45f to Color(0xFF6C8CFF).copy(alpha = 0.14f * on01),
                        1f to Color.Transparent,
                        center = c, radius = gr,
                    ), gr, c,
                )
                // faint expanding rings
                for (k in 0..1) {
                    val t = (ringA.value + k * 0.5f) % 1f
                    drawCircle(HandsColors.pill.copy(alpha = 0.16f * (1f - t) * on01), r * (1.06f + 0.34f * t), c, style = Stroke(hair))
                }
            }
            // body: dark glass -> luminous off-white
            val glassTop = Color(0xFF232326)
            val glassBottom = Color(0xFF101011)
            val coreTop = Color(0xFFF7F5EF)
            val coreBottom = Color(0xFFDEDBD2)
            drawCircle(
                Brush.linearGradient(
                    listOf(lerp(glassTop, coreTop, on01), lerp(glassBottom, coreBottom, on01)),
                    Offset(c.x - r * 0.5f, c.y - r), Offset(c.x + r * 0.5f, c.y + r),
                ),
                r, c,
            )
            // inner light
            drawCircle(
                Brush.radialGradient(
                    listOf(Color.White.copy(alpha = 0.10f + 0.35f * on01), Color.Transparent),
                    Offset(c.x - r * 0.25f, c.y - r * 0.45f), r * 0.9f,
                ),
                r, c,
            )
            // rim: hairline when off, thin luminous when on
            drawCircle(
                Brush.sweepGradient(
                    listOf(
                        Color.White.copy(alpha = lerpF(0.24f, 0.95f, on01)),
                        Color.White.copy(alpha = lerpF(0.06f, 0.55f, on01)),
                        Color.White.copy(alpha = lerpF(0.14f, 0.8f, on01)),
                        Color.White.copy(alpha = lerpF(0.06f, 0.55f, on01)),
                        Color.White.copy(alpha = lerpF(0.24f, 0.95f, on01)),
                    ),
                    c,
                ),
                r - hair / 2, c, style = Stroke(lerpF(hair, 1.6.dp.toPx(), on01)),
            )
            if (busy) {
                drawArc(
                    HandsColors.pill.copy(alpha = 0.85f), spin.value * 360f, 70f, false,
                    topLeft = Offset(c.x - r - 8.dp.toPx(), c.y - r - 8.dp.toPx()),
                    size = androidx.compose.ui.geometry.Size((r + 8.dp.toPx()) * 2, (r + 8.dp.toPx()) * 2),
                    style = Stroke(2.dp.toPx(), cap = StrokeCap.Round),
                )
            }
        }
        Icon(
            HandsIcons.Power, null,
            tint = lerp(Color(0xFF7A7A80), HandsColors.onPill, progress.coerceIn(0f, 1f)),
            modifier = Modifier.size(44.dp),
        )
    }
}

private fun lerpF(a: Float, b: Float, t: Float) = a + (b - a) * t
