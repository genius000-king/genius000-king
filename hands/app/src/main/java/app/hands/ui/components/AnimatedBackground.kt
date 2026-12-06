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
import androidx.compose.foundation.layout.BoxScope
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.runtime.Composable
import androidx.compose.runtime.State
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.ImageShader
import androidx.compose.ui.graphics.ShaderBrush
import androidx.compose.ui.graphics.TileMode
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.platform.LocalDensity
import app.hands.ui.theme.HandsColors
import app.hands.ui.theme.LocalMotionEnabled
import kotlin.random.Random

/** 256x256 film grain, generated once per process: random luminance at ~5% alpha. Static, never flickers. */
private val grainBitmap: ImageBitmap by lazy {
    val size = 256
    val rnd = Random(7)
    val px = IntArray(size * size) {
        val l = rnd.nextInt(256)
        val a = 13 // ~5%
        (a shl 24) or (l shl 16) or (l shl 8) or l
    }
    android.graphics.Bitmap.createBitmap(px, size, size, android.graphics.Bitmap.Config.ARGB_8888).asImageBitmap()
}

@Composable
private fun drift(period: Int, delayFraction: Float = 0f): State<Float> {
    if (!LocalMotionEnabled.current) return remember { mutableFloatStateOf(delayFraction) }
    val t = rememberInfiniteTransition(label = "bg")
    return t.animateFloat(
        initialValue = 0f, targetValue = 1f,
        animationSpec = infiniteRepeatable(tween(period * 1000, easing = LinearEasing), RepeatMode.Restart),
        label = "drift",
    )
}

/**
 * Solid bg, radial glow slightly above middle, three drifting soft blobs (two white, one cool),
 * and a static film-grain overlay. Animated values are only read inside the draw lambda.
 */
@Composable
fun AnimatedBackground(modifier: Modifier = Modifier, content: @Composable BoxScope.() -> Unit = {}) {
    val a = drift(22)
    val b = drift(26)
    val c = drift(18)
    val density = LocalDensity.current.density
    val easing = FastOutSlowInEasing
    Box(modifier.fillMaxSize()) {
        Canvas(Modifier.fillMaxSize()) {
            drawRect(HandsColors.bg)
            val w = size.width
            val h = size.height
            drawRect(
                Brush.radialGradient(
                    colors = listOf(HandsColors.bgGlow, HandsColors.bg),
                    center = Offset(w / 2f, h * 0.38f),
                    radius = maxOf(w, h) * 0.75f,
                ),
            )
            fun blob(phase: Float, cx: Float, cy: Float, ax: Float, ay: Float, radiusDp: Float, color: Color) {
                // ping-pong 0..1..0 with ease-in-out, along a Lissajous-ish path
                val tri = if (phase < 0.5f) phase * 2f else (1f - phase) * 2f
                val e = easing.transform(tri)
                val r = radiusDp * density
                val center = Offset(w * cx + (e - 0.5f) * ax * w, h * cy + (0.5f - e) * ay * h)
                drawCircle(
                    Brush.radialGradient(listOf(color, Color.Transparent), center = center, radius = r),
                    radius = r, center = center,
                )
            }
            blob(a.value, 0.18f, 0.16f, 0.35f, 0.10f, 220f, Color.White.copy(alpha = 0.055f))
            blob(b.value, 0.85f, 0.55f, -0.30f, 0.12f, 250f, HandsColors.glowCool)
            blob(c.value, 0.30f, 0.90f, 0.40f, 0.06f, 200f, Color.White.copy(alpha = 0.04f))
            drawRect(ShaderBrush(ImageShader(grainBitmap, TileMode.Repeated, TileMode.Repeated)))
        }
        content()
    }
}
