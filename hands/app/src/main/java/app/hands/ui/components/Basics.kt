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

/** Label (secondary) above value (primary, large), like the reference stat tiles. */
@Composable
fun StatTile(label: String, value: String, modifier: Modifier = Modifier) {
    Column(
        modifier
            .clip(HandsShapes.card)
            .background(HandsColors.surface, HandsShapes.card)
            .border(1.dp, HandsColors.stroke, HandsShapes.card)
            .padding(horizontal = 20.dp, vertical = 18.dp),
        verticalArrangement = Arrangement.spacedBy(6.dp),
    ) {
        Text(label, style = HandsType.label, maxLines = 1)
        Text(value, style = HandsType.headline.copy(fontSize = 22.sp), maxLines = 1)
    }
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
 * Segmented control with ONE sliding spring indicator (shared, not per-item fade). All segments share the
 * widest segment's width (or split the available width when [fill]), so the indicator maths is exact in LTR and RTL.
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
    var itemWidth by remember { mutableIntStateOf(0) }
    val pos by animateFloatAsState(
        selectedIndex.toFloat(),
        if (LocalMotionEnabled.current) spring(Motion.SPRING_DAMPING, 330f) else androidx.compose.animation.core.snap(),
        label = "segPos",
    )
    Box(
        modifier
            .clip(HandsShapes.pill)
            .border(1.dp, HandsColors.strokeStrong, HandsShapes.pill)
            .padding(4.dp),
    ) {
        if (itemWidth > 0) {
            Box(
                Modifier
                    .offset { IntOffset(((if (rtl) -pos else pos) * itemWidth).roundToInt(), 0) }
                    .width(with(androidx.compose.ui.platform.LocalDensity.current) { itemWidth.toDp() })
                    .height(itemHeight)
                    .clip(HandsShapes.pill)
                    .background(HandsColors.pill),
            )
        }
        EqualWidthRow(fill = fill, onItemWidth = { itemWidth = it }) {
            options.forEachIndexed { i, label ->
                val c by animateColorAsState(
                    if (i == selectedIndex) HandsColors.onPill else HandsColors.textPrimary,
                    handsSpring(), label = "segText",
                )
                Box(
                    Modifier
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

@Composable
private fun EqualWidthRow(fill: Boolean, onItemWidth: (Int) -> Unit, content: @Composable () -> Unit) {
    androidx.compose.ui.layout.Layout(content = content) { measurables, constraints ->
        val n = measurables.size.coerceAtLeast(1)
        val natural = measurables.maxOfOrNull { it.maxIntrinsicWidth(constraints.maxHeight) } ?: 0
        val w = if (fill && constraints.hasBoundedWidth) constraints.maxWidth / n else natural.coerceAtMost(if (constraints.hasBoundedWidth) constraints.maxWidth / n else natural)
        val placeables = measurables.map { it.measure(androidx.compose.ui.unit.Constraints.fixed(w, measurables.maxOf { m -> m.minIntrinsicHeight(w) })) }
        onItemWidth(w)
        layout(w * n, placeables.maxOfOrNull { it.height } ?: 0) {
            placeables.forEachIndexed { i, p -> p.placeRelative(i * w, 0) }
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
            }
            .border(1.dp, HandsColors.strokeStrong, CircleShape)
            .pressable(role = Role.Switch, haptic = true, onClick = { onCheckedChange(!checked) })
            .semantics { if (label != null) contentDescription = label },
    ) {
        Box(
            Modifier
                .align(Alignment.CenterStart)
                .padding(start = 5.dp)
                .offset {
                    val travel = (trackW - thumb - 10.dp).toPx()
                    IntOffset((travel * progress * (if (rtl) -1f else 1f)).roundToInt(), 0)
                }
                .size(thumb)
                .background(
                    androidx.compose.ui.graphics.lerp(HandsColors.toggleThumbOff, HandsColors.onPill, progress),
                    CircleShape,
                ),
        )
    }
}
