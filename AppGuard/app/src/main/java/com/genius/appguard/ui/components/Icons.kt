package com.genius.appguard.ui.components

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.size
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import com.genius.appguard.appContainer
import com.genius.appguard.domain.model.OverlayShape
import com.genius.appguard.ui.theme.Palette

/** Shield mark used for the logo tile and empty states. */
@Composable
fun ShieldMark(modifier: Modifier = Modifier, size: Dp = 24.dp, color: Color = Palette.TextPrimary, accent: Color = Palette.Danger) {
    Canvas(modifier.size(size)) {
        val w = this.size.width; val h = this.size.height
        val p = Path().apply {
            moveTo(w * 0.5f, h * 0.06f)
            lineTo(w * 0.88f, h * 0.2f)
            cubicTo(w * 0.88f, h * 0.58f, w * 0.72f, h * 0.82f, w * 0.5f, h * 0.95f)
            cubicTo(w * 0.28f, h * 0.82f, w * 0.12f, h * 0.58f, w * 0.12f, h * 0.2f)
            close()
        }
        drawPath(p, color, style = Stroke(w * 0.085f, join = androidx.compose.ui.graphics.StrokeJoin.Round))
        drawCircle(accent, radius = w * 0.13f, center = Offset(w * 0.5f, h * 0.47f))
    }
}

/** Tiny preview of a shield shape for lists and pickers. */
@Composable
fun ShapeGlyph(shape: OverlayShape, color: Color, modifier: Modifier = Modifier, size: Dp = 22.dp) {
    Canvas(modifier.size(size)) {
        val s = this.size.minDimension
        val stroke = Stroke(s * 0.09f, cap = StrokeCap.Round)
        when (shape) {
            OverlayShape.CIRCLE -> {
                drawCircle(color, radius = s * 0.42f, style = stroke)
                drawLine(color, Offset(s * 0.22f, s * 0.22f), Offset(s * 0.78f, s * 0.78f), stroke.width, StrokeCap.Round)
            }
            OverlayShape.ROUNDED -> drawRoundRect(color, Offset(s * 0.1f, s * 0.1f), Size(s * 0.8f, s * 0.8f), CornerRadius(s * 0.22f), style = stroke)
            OverlayShape.CROSS -> {
                drawLine(color, Offset(s * 0.15f, s * 0.15f), Offset(s * 0.85f, s * 0.85f), stroke.width * 1.2f, StrokeCap.Round)
                drawLine(color, Offset(s * 0.85f, s * 0.15f), Offset(s * 0.15f, s * 0.85f), stroke.width * 1.2f, StrokeCap.Round)
            }
        }
    }
}

@Composable
fun rememberAppIcon(packageName: String, size: Dp = 44.dp): ImageBitmap? {
    val context = LocalContext.current
    val px = with(LocalDensity.current) { size.roundToPx() }
    var icon by remember(packageName) { mutableStateOf<ImageBitmap?>(null) }
    LaunchedEffect(packageName, px) {
        icon = context.appContainer.apps.icon(packageName, px)?.asImageBitmap()
    }
    return icon
}
