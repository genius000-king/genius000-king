package app.hands.ui.components

import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.spring
import androidx.compose.animation.core.tween
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.layout.onSizeChanged
import app.hands.ui.theme.HandsColors
import app.hands.ui.theme.HandsDims
import app.hands.ui.theme.HandsShapes
import app.hands.ui.theme.HandsType
import app.hands.ui.theme.LocalMotionEnabled
import app.hands.ui.theme.Motion
import app.hands.ui.theme.handsSpring
import kotlin.math.roundToInt

val StrokeThin = BorderStroke(1.dp, HandsColors.stroke)

/** Surface + 1dp stroke + radius 28. Optionally clickable (with press scale). */
@Composable
fun GlassCard(
    modifier: Modifier = Modifier,
    onClick: (() -> Unit)? = null,
    borderColor: Color = HandsColors.stroke,
    content: @Composable ColumnScope.() -> Unit,
) {
    val base = modifier
        .clip(HandsShapes.card)
        .background(HandsColors.surface, HandsShapes.card)
        .border(1.dp, borderColor, HandsShapes.card)
    val m = if (onClick != null) base.pressable(onClick = onClick) else base
    Column(m.padding(HandsDims.cardPadding), content = content)
}

@Composable
fun CircleIconButton(
    icon: ImageVector,
    contentDescription: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    size: androidx.compose.ui.unit.Dp = HandsDims.circleButton,
    tint: Color = HandsColors.textPrimary,
    borderColor: Color = HandsColors.strokeStrong,
) {
    Box(
        modifier
            .size(size)
            .clip(CircleShape)
            .border(1.dp, borderColor, CircleShape)
            .pressable(haptic = false, onClick = onClick)
            .semantics { this.contentDescription = contentDescription },
        contentAlignment = Alignment.Center,
    ) {
        Icon(icon, null, tint = tint, modifier = Modifier.size(22.dp))
    }
}

/** Full-width `pill` coloured button, 56dp, text #111 / 600. */
@Composable
fun PrimaryPill(
    text: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    enabled: Boolean = true,
    container: Color = HandsColors.pill,
    content: Color = HandsColors.onPill,
    leading: ImageVector? = null,
) {
    val bg by animateColorAsState(if (enabled) container else container.copy(alpha = 0.22f), handsSpring(), label = "pillBg")
    val fg by animateColorAsState(if (enabled) content else content.copy(alpha = 0.45f), handsSpring(), label = "pillFg")
    Row(
        modifier
            .fillMaxWidth()
            .height(HandsDims.primaryHeight)
            .clip(HandsShapes.pill)
            .background(bg)
            .pressable(enabled = enabled, haptic = true, onClick = onClick),
        horizontalArrangement = Arrangement.Center,
        verticalAlignment = Alignment.CenterVertically,
    ) {
        if (leading != null) {
            Icon(leading, null, tint = fg, modifier = Modifier.size(20.dp))
            Box(Modifier.width(8.dp))
        }
        Text(text, style = HandsType.body.copy(fontWeight = FontWeight.SemiBold, color = fg))
    }
}

/** Outlined secondary pill (e.g. "Cancel"). */
@Composable
fun OutlinePill(text: String, onClick: () -> Unit, modifier: Modifier = Modifier, tint: Color = HandsColors.textPrimary) {
    Box(
        modifier
            .height(HandsDims.primaryHeight)
            .clip(HandsShapes.pill)
            .border(1.dp, HandsColors.strokeStrong, HandsShapes.pill)
            .pressable(onClick = onClick)
            .padding(horizontal = 26.dp),
        contentAlignment = Alignment.Center,
    ) { Text(text, style = HandsType.body.copy(fontWeight = FontWeight.SemiBold, color = tint)) }
}

/**
 * Segmented control with ONE sliding spring indicator (shared, not per-item fade). Segments are equal width
 * (the widest label, or the full width when [fill]); the indicator is drawn behind the row from the same
 * measured width, with the x origin mirrored in RTL, so it always covers the selected item.
 */
@Composable
fun PillSegmented(
    options: List<String>,
    selectedIndex: Int,
    onSelect: (Int) -> Unit,
    modifier: Modifier = Modifier,
    itemHeight: androidx.compose.ui.unit.Dp = 40.dp,
    fill: Boolean = false,
) {
    val rtl = LocalLayoutDirection.current == LayoutDirection.Rtl
    val pos by animateFloatAsState(
        selectedIndex.toFloat(),
        if (LocalMotionEnabled.current) spring(Motion.SPRING_DAMPING, 330f) else androidx.compose.animation.core.snap(),
        label = "segPos",
    )
    val n = options.size.coerceAtLeast(1)
    Box(
        modifier
            .clip(HandsShapes.pill)
            .border(1.dp, HandsColors.strokeStrong, HandsShapes.pill)
            .padding(4.dp),
    ) {
        Row(
            (if (fill) Modifier.fillMaxWidth() else Modifier.width(androidx.compose.foundation.layout.IntrinsicSize.Max))
                .drawBehind {
                    val w = size.width / n
                    val x = if (rtl) size.width - (pos + 1f) * w else pos * w
                    drawRoundRect(
                        HandsColors.pill, Offset(x, 0f), androidx.compose.ui.geometry.Size(w, size.height),
                        androidx.compose.ui.geometry.CornerRadius(size.height / 2f),
                    )
                },
        ) {
            options.forEachIndexed { i, label ->
                val c by animateColorAsState(
                    if (i == selectedIndex) HandsColors.onPill else HandsColors.textPrimary,
                    handsSpring(), label = "segText",
                )
                Box(
                    Modifier
                        .weight(1f)
                        .height(itemHeight)
                        .clip(HandsShapes.pill)
                        .pressable(role = Role.Tab, onClick = { onSelect(i) })
                        .padding(horizontal = 16.dp),
                    contentAlignment = Alignment.Center,
                ) {
                    Text(label, style = HandsType.label.copy(color = c, fontWeight = FontWeight.Medium, fontSize = 15.sp), maxLines = 1, textAlign = TextAlign.Center)
                }
            }
        }
    }
}

/** 8dp status dot, optional slow pulse halo. */
@Composable
fun StatusDot(color: Color = HandsColors.success, pulse: Boolean = true, modifier: Modifier = Modifier) {
    val motion = LocalMotionEnabled.current && pulse
    val p = if (motion) {
        rememberInfiniteTransition(label = "dot").animateFloat(
            0f, 1f, infiniteRepeatable(tween(2200, easing = LinearEasing), RepeatMode.Restart), label = "dotPulse",
        ).value
    } else 0f
    Canvas(modifier.size(18.dp)) {
        val c = Offset(size.width / 2, size.height / 2)
        if (motion) drawCircle(color.copy(alpha = 0.35f * (1f - p)), radius = 4.dp.toPx() + 5.dp.toPx() * p, center = c)
        drawCircle(color, radius = 4.dp.toPx(), center = c)
    }
}

/** Track dark with stroke, thumb grey; on = pill track + dark thumb. Spring animated. */
@Composable
fun HandsToggle(checked: Boolean, onCheckedChange: (Boolean) -> Unit, modifier: Modifier = Modifier, label: String? = null) {
    val rtl = LocalLayoutDirection.current == LayoutDirection.Rtl
    val progress by animateFloatAsState(if (checked) 1f else 0f, handsSpring(), label = "toggle")
    val trackW = 54.dp
    val trackH = 32.dp
    val thumb = 22.dp
    Box(
        modifier
            .size(trackW, trackH)
            .clip(CircleShape)
            .drawBehind {
                val p = progress.coerceIn(0f, 1f)
                drawRect(androidx.compose.ui.graphics.lerp(HandsColors.surfaceRaised, HandsColors.pill, p))
                // thumb: travels toward the end edge (mirrored in RTL), drawn here so it can never be clipped/misplaced
                val pad = 5.dp.toPx()
                val d = thumb.toPx()
                val xLtr = pad + (size.width - 2 * pad - d) * p
                val x = if (rtl) size.width - d - xLtr else xLtr
                drawCircle(
                    androidx.compose.ui.graphics.lerp(HandsColors.toggleThumbOff, HandsColors.onPill, p),
                    d / 2f, Offset(x + d / 2f, size.height / 2f),
                )
            }
            .border(1.dp, HandsColors.strokeStrong, CircleShape)
            .pressable(role = Role.Switch, haptic = true, onClick = { onCheckedChange(!checked) })
            .semantics { if (label != null) contentDescription = label },
    )
}
