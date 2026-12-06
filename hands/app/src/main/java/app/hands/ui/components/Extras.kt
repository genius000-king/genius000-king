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

/** Mini version of the launcher mark: dark tile, cool glow, dot and two thinning rings. */
@Composable
fun AppMark(size: Dp = 36.dp, modifier: Modifier = Modifier) {
    Canvas(
        modifier
            .size(size)
            .clip(RoundedCornerShape(size * 0.28f))
            .background(Color(0xFF111112))
            .border(1.dp, HandsColors.stroke, RoundedCornerShape(size * 0.28f)),
    ) {
        val c = Offset(this.size.width / 2, this.size.height * 0.46f)
        val u = this.size.minDimension
        drawCircle(Brush.radialGradient(listOf(Color(0xFF6C8CFF).copy(alpha = 0.30f), Color.Transparent), c, u * 0.55f), u * 0.55f, c)
        drawCircle(HandsColors.pill.copy(alpha = 0.35f), u * 0.33f, c, style = Stroke(u * 0.022f))
        drawCircle(HandsColors.pill.copy(alpha = 0.65f), u * 0.23f, c, style = Stroke(u * 0.035f))
        drawCircle(HandsColors.pill, u * 0.105f, c)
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
