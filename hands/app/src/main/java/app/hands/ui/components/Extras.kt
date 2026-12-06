package app.hands.ui.components

import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.spring
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.scaleIn
import androidx.compose.animation.scaleOut
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.animation.animateContentSize
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Icon
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.PathMeasure
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import app.hands.ui.theme.HandsColors
import app.hands.ui.theme.LocalMotionEnabled
import com.google.zxing.BarcodeFormat
import com.google.zxing.EncodeHintType
import com.google.zxing.qrcode.QRCodeWriter
import com.google.zxing.qrcode.decoder.ErrorCorrectionLevel
import kotlinx.coroutines.delay

/** Launcher mark on its dark tile: same geometry as `ic_launcher_foreground` (108 grid, dot at 52,56). */
@Composable
fun AppMark(size: Dp = 36.dp, modifier: Modifier = Modifier) {
    val shape = RoundedCornerShape(size * 0.3f)
    Canvas(
        modifier
            .size(size)
            .clip(shape)
            .background(Color(0xFF111112))
            .border(1.dp, HandsColors.stroke, shape),
    ) {
        val k = this.size.minDimension / 108f
        val c = Offset(52f * k, 56f * k)
        val tile = Color(0xFF2A2A2E)
        drawCircle(Brush.radialGradient(listOf(tile, Color.Transparent), Offset(54f * k, 48f * k), 64f * k), 64f * k, Offset(54f * k, 48f * k))
        drawCircle(Brush.radialGradient(listOf(Color(0xFF6C8CFF).copy(alpha = 0.22f), Color.Transparent), c, 40f * k), 40f * k, c)
        drawCircle(Brush.radialGradient(listOf(HandsColors.pill.copy(alpha = 0.2f), Color.Transparent), c, 15f * k), 15f * k, c)
        val hair = maxOf(0.7.dp.toPx(), 0.6f * k)
        val p = HandsColors.pill
        fun ripple(r: Float, dim: Float, bright: Float, w: Float) = drawCircle(
            Brush.sweepGradient(listOf(p.copy(alpha = dim), p.copy(alpha = bright), p.copy(alpha = dim)), c),
            r * k, c, style = Stroke(w),
        )
        ripple(31f, 0f, 0.30f, hair * 0.8f)
        ripple(20f, 0.08f, 0.70f, hair * 1.2f)
        drawCircle(p, 8f * k, c)
    }
}

/** Check mark whose path draws itself (0 -> 1), inside a soft green disc. */
@Composable
fun AnimatedCheck(visible: Boolean, size: Dp = 40.dp, modifier: Modifier = Modifier) {
    val motion = LocalMotionEnabled.current
    val p = remember { Animatable(if (visible && !motion) 1f else 0f) }
    LaunchedEffect(visible) {
        if (visible) p.animateTo(1f, if (motion) tween(420, 80) else tween(0)) else p.snapTo(0f)
    }
    val pop by animateFloatAsState(if (visible) 1f else 0.6f, spring(0.55f, 420f), label = "checkPop")
    Canvas(modifier.size(size)) {
        val s = this.size.minDimension
        val c = Offset(s / 2, s / 2)
        drawCircle(HandsColors.success.copy(alpha = 0.16f * p.value.coerceIn(0f, 1f)), s / 2 * pop, c)
        drawCircle(HandsColors.success.copy(alpha = 0.55f * p.value.coerceIn(0f, 1f)), s / 2 * pop - 0.5.dp.toPx(), c, style = Stroke(1.dp.toPx()))
        val path = Path().apply {
            moveTo(s * 0.29f, s * 0.52f); lineTo(s * 0.44f, s * 0.67f); lineTo(s * 0.72f, s * 0.36f)
        }
        val seg = Path()
        val pm = PathMeasure(); pm.setPath(path, false)
        pm.getSegment(0f, pm.length * p.value, seg, true)
        drawPath(seg, HandsColors.success, style = Stroke(2.6.dp.toPx(), cap = StrokeCap.Round, join = androidx.compose.ui.graphics.StrokeJoin.Round))
    }
}

/** Copy icon that morphs into a check for 1.5 s after a press. */
@Composable
fun CopyButton(onCopy: () -> Unit, contentDescription: String, modifier: Modifier = Modifier, size: Dp = 44.dp) {
    var done by remember { mutableStateOf(false) }
    LaunchedEffect(done) { if (done) { delay(1500); done = false } }
    Box(modifier) {
        CircleIconButtonContent(size, contentDescription, { onCopy(); done = true }) {
            AnimatedContent(
                done,
                transitionSpec = { (fadeIn(tween(160)) + scaleIn(spring(0.6f, 500f), 0.5f)) togetherWith (fadeOut(tween(120)) + scaleOut(targetScale = 0.5f)) },
                label = "copyMorph",
            ) { d ->
                if (d) Icon(HandsIcons.Check, null, tint = HandsColors.success, modifier = Modifier.size(20.dp))
                else Icon(HandsIcons.Copy, null, tint = HandsColors.textPrimary, modifier = Modifier.size(20.dp))
            }
        }
    }
}

@Composable
private fun CircleIconButtonContent(size: Dp, cd: String, onClick: () -> Unit, content: @Composable () -> Unit) {
    Box(
        Modifier
            .size(size)
            .clip(CircleShape)
            .border(1.dp, HandsColors.strokeStrong, CircleShape)
            .pressable(haptic = true, onClick = onClick)
            .semantics { contentDescription = cd },
        contentAlignment = Alignment.Center,
    ) { content() }
}

/** QR code drawn from zxing's bit matrix: dark modules on an off-white rounded plate (scanner friendly). */
@Composable
fun QrCode(content: String, modifier: Modifier = Modifier, size: Dp = 220.dp) {
    val matrix = remember(content) {
        runCatching {
            QRCodeWriter().encode(content, BarcodeFormat.QR_CODE, 0, 0, mapOf(EncodeHintType.ERROR_CORRECTION to ErrorCorrectionLevel.M, EncodeHintType.MARGIN to 0))
        }.getOrNull()
    }
    Canvas(
        modifier
            .size(size)
            .clip(RoundedCornerShape(24.dp))
            .background(HandsColors.pill),
    ) {
        val m = matrix ?: return@Canvas
        val pad = this.size.minDimension * 0.07f
        val cell = (this.size.minDimension - pad * 2) / m.width
        val dark = Color(0xFF111111)
        for (y in 0 until m.height) for (x in 0 until m.width) {
            if (m.get(x, y)) drawRoundRect(dark, Offset(pad + x * cell, pad + y * cell), Size(cell + 0.6f, cell + 0.6f), androidx.compose.ui.geometry.CornerRadius(cell * 0.18f))
        }
    }
}

/** Shimmering text-like bar used while something is connecting. */
@Composable
fun shimmerAlpha(): Float {
    if (!LocalMotionEnabled.current) return 0.7f
    val t = rememberInfiniteTransition(label = "shimmer")
    return t.animateFloat(0.45f, 1f, infiniteRepeatable(tween(900, easing = LinearEasing), RepeatMode.Reverse), label = "shimmerA").value
}

/** Title row with a rotating chevron that expands/collapses [content] with a spring. */
@Composable
fun Collapsible(title: String, modifier: Modifier = Modifier, initiallyOpen: Boolean = false, content: @Composable () -> Unit) {
    var open by remember { mutableStateOf(initiallyOpen) }
    val rot by animateFloatAsState(if (open) 180f else 0f, spring(0.82f, 380f), label = "chev")
    androidx.compose.foundation.layout.Column(
        modifier
            .androidxFill()
            .clip(RoundedCornerShape(20.dp))
            .border(1.dp, HandsColors.stroke, RoundedCornerShape(20.dp))
            .animateContentSize(spring(0.85f, 380f)),
    ) {
        androidx.compose.foundation.layout.Row(
            Modifier.androidxFill().pressable { open = !open }.padding(horizontal = 16.dp, vertical = 14.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = androidx.compose.foundation.layout.Arrangement.SpaceBetween,
        ) {
            androidx.compose.material3.Text(title, style = app.hands.ui.theme.HandsType.body.copy(fontWeight = androidx.compose.ui.text.font.FontWeight.Medium))
            Icon(HandsIcons.ChevronDown, null, tint = HandsColors.textSecondary, modifier = Modifier.size(20.dp).graphicsLayer { rotationZ = rot })
        }
        if (open) androidx.compose.foundation.layout.Box(Modifier.padding(start = 12.dp, end = 12.dp, bottom = 12.dp)) { content() }
    }
}

private fun Modifier.androidxFill(): Modifier = this.then(Modifier.fillMaxWidth())
