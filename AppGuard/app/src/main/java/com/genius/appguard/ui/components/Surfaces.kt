package com.genius.appguard.ui.components

import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.animateDpAsState
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.spring
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxScope
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.RowScope
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.draw.scale
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.Shape
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.genius.appguard.ui.theme.Palette
import kotlin.random.Random

/**
 * Background: deep charcoal with a few large, blurred light blobs and a fine grain,
 * like light leaking behind frosted glass.
 */
@Composable
fun AmbientBackground(modifier: Modifier = Modifier, content: @Composable BoxScope.() -> Unit) {
    val grain = remember {
        val rnd = Random(7)
        List(900) { Triple(rnd.nextFloat(), rnd.nextFloat(), rnd.nextFloat()) }
    }
    Box(
        modifier
            .fillMaxSize()
            .background(Palette.Canvas)
            .drawBehind {
                fun glow(cx: Float, cy: Float, radius: Float, alpha: Float) = drawCircle(
                    brush = Brush.radialGradient(
                        listOf(Palette.Glow.copy(alpha = alpha), Color.Transparent),
                        center = Offset(cx, cy), radius = radius,
                    ),
                    radius = radius, center = Offset(cx, cy),
                )
                drawRect(Brush.verticalGradient(listOf(Color(0xFF161616), Palette.Canvas, Palette.CanvasDeep)))
                glow(size.width * 0.28f, size.height * 0.05f, size.width * 0.55f, 0.07f)
                glow(size.width * 0.95f, size.height * 0.38f, size.width * 0.45f, 0.045f)
                glow(size.width * 0.08f, size.height * 0.93f, size.width * 0.38f, 0.06f)
                for ((x, y, a) in grain) {
                    drawCircle(Color.White.copy(alpha = 0.012f + a * 0.02f), radius = 0.9f, center = Offset(x * size.width, y * size.height))
                }
            },
        content = content,
    )
}

private val CardShape = RoundedCornerShape(30.dp)
private val TileShape = RoundedCornerShape(26.dp)

/** Large translucent card with a hairline border (the "sheet" look of the reference). */
@Composable
fun GlassCard(
    modifier: Modifier = Modifier,
    shape: Shape = CardShape,
    contentPadding: PaddingValues = PaddingValues(22.dp),
    onClick: (() -> Unit)? = null,
    content: @Composable ColumnScope.() -> Unit,
) {
    Column(
        modifier
            .clip(shape)
            .background(Brush.verticalGradient(listOf(Color(0xF21C1C1C), Color(0xF2171717))))
            .border(1.dp, Palette.Hairline, shape)
            .then(if (onClick != null) Modifier.clickable(onClick = onClick) else Modifier)
            .padding(contentPadding),
        content = content,
    )
}

/** Inner tile: darker than the card, same hairline. Label on top, big value below. */
@Composable
fun StatTile(label: String, value: String, modifier: Modifier = Modifier, accent: Color? = null) {
    Column(
        modifier
            .clip(TileShape)
            .background(Palette.Tile)
            .border(1.dp, Palette.Hairline, TileShape)
            .padding(horizontal = 20.dp, vertical = 18.dp),
        verticalArrangement = Arrangement.spacedBy(6.dp),
    ) {
        Text(label, style = MaterialTheme.typography.bodyMedium, color = Palette.TextSecondary, maxLines = 1, overflow = TextOverflow.Ellipsis)
        Row(verticalAlignment = Alignment.CenterVertically) {
            if (accent != null) {
                LiveDot(accent)
                Spacer(Modifier.width(8.dp))
            }
            Text(value, style = MaterialTheme.typography.headlineSmall.copy(fontWeight = androidx.compose.ui.text.font.FontWeight.Medium), color = Palette.TextPrimary, maxLines = 1)
        }
    }
}

@Composable
fun LiveDot(color: Color, size: Dp = 9.dp) {
    Box(Modifier.size(size).clip(CircleShape).background(color))
}


/** The ivory call-to-action pill ("+ محادثة جديدة" in the reference). */
@Composable
fun PrimaryPillButton(
    text: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    icon: ImageVector? = null,
    enabled: Boolean = true,
) {
    val interaction = remember { MutableInteractionSource() }
    val pressed by interaction.collectIsPressedAsState()
    val scale by animateFloatAsState(if (pressed) 0.97f else 1f, spring(stiffness = 600f), label = "pill")
    val bg by animateColorAsState(if (enabled) Palette.Ivory else Palette.Ivory.copy(alpha = 0.25f), label = "pillBg")
    Row(
        modifier
            .scale(scale)
            .height(58.dp)
            .clip(CircleShape)
            .background(bg)
            .clickable(interaction, indication = null, enabled = enabled, onClick = onClick)
            .padding(horizontal = 28.dp),
        horizontalArrangement = Arrangement.Center,
        verticalAlignment = Alignment.CenterVertically,
    ) {
        if (icon != null) {
            Icon(icon, null, tint = Palette.OnIvory, modifier = Modifier.size(22.dp))
            Spacer(Modifier.width(12.dp))
        }
        Text(text, style = MaterialTheme.typography.titleMedium, color = Palette.OnIvory)
    }
}

/** Outlined pill used for secondary actions ("إلغاء"). */
@Composable
fun GhostPillButton(text: String, onClick: () -> Unit, modifier: Modifier = Modifier, color: Color = Palette.TextPrimary) {
    val interaction = remember { MutableInteractionSource() }
    val pressed by interaction.collectIsPressedAsState()
    val scale by animateFloatAsState(if (pressed) 0.96f else 1f, label = "ghost")
    Box(
        modifier
            .scale(scale)
            .height(58.dp)
            .clip(CircleShape)
            .border(1.dp, Palette.HairlineStrong, CircleShape)
            .clickable(interaction, indication = null, onClick = onClick)
            .padding(horizontal = 26.dp),
        contentAlignment = Alignment.Center,
    ) {
        Text(text, style = MaterialTheme.typography.titleMedium, color = color)
    }
}

/** Round outlined icon button (the close / settings circles). */
@Composable
fun CircleIconButton(icon: ImageVector, contentDescription: String?, onClick: () -> Unit, modifier: Modifier = Modifier, size: Dp = 52.dp) {
    val interaction = remember { MutableInteractionSource() }
    val pressed by interaction.collectIsPressedAsState()
    val scale by animateFloatAsState(if (pressed) 0.92f else 1f, label = "circle")
    Box(
        modifier
            .scale(scale)
            .size(size)
            .clip(CircleShape)
            .background(Color(0x14FFFFFF).copy(alpha = if (pressed) 0.12f else 0.03f))
            .border(1.dp, Palette.HairlineStrong, CircleShape)
            .clickable(interaction, indication = null, onClick = onClick),
        contentAlignment = Alignment.Center,
    ) {
        Icon(icon, contentDescription, tint = Palette.TextPrimary, modifier = Modifier.size(size * 0.42f))
    }
}

/** Segmented control: pill track with an ivory thumb that slides between options. */
@Composable
fun SegmentedPill(options: List<String>, selected: Int, onSelect: (Int) -> Unit, modifier: Modifier = Modifier) {
    val shape = CircleShape
    Box(
        modifier
            .clip(shape)
            .border(1.dp, Palette.Hairline, shape)
            .background(Color(0x66000000))
            .padding(5.dp),
    ) {
        androidx.compose.foundation.layout.BoxWithConstraints {
            val segment = maxWidth / options.size
            val offset by animateDpAsState(segment * selected, spring(dampingRatio = 0.8f, stiffness = 500f), label = "seg")
            Box(
                Modifier
                    .offset(x = offset)
                    .width(segment)
                    .height(46.dp)
                    .clip(shape)
                    .background(Palette.Ivory),
            )
            Row(Modifier.fillMaxWidth()) {
                options.forEachIndexed { index, label ->
                    val color by animateColorAsState(if (index == selected) Palette.OnIvory else Palette.TextSecondary, tween(220), label = "segText")
                    Box(
                        Modifier
                            .weight(1f)
                            .height(46.dp)
                            .clip(shape)
                            .clickable(remember { MutableInteractionSource() }, indication = null) { onSelect(index) },
                        contentAlignment = Alignment.Center,
                    ) {
                        Text(label, style = MaterialTheme.typography.labelLarge.copy(fontSize = 14.sp), color = color, maxLines = 1, softWrap = false)
                    }
                }
            }
        }
    }
}

/** Minimal switch in the reference's style: grey knob when off, ivory track when on. */
@Composable
fun GuardSwitch(checked: Boolean, onCheckedChange: (Boolean) -> Unit, modifier: Modifier = Modifier) {
    val track by animateColorAsState(if (checked) Palette.Ivory else Color(0xFF2A2A2A), label = "track")
    val knob by animateColorAsState(if (checked) Palette.OnIvory else Color(0xFFB5B3AE), label = "knob")
    val x by animateDpAsState(if (checked) 22.dp else 0.dp, spring(dampingRatio = 0.7f, stiffness = 700f), label = "knobX")
    Box(
        modifier
            .width(54.dp)
            .height(32.dp)
            .clip(CircleShape)
            .background(track)
            .border(1.dp, Palette.Hairline, CircleShape)
            .clickable(remember { MutableInteractionSource() }, indication = null) { onCheckedChange(!checked) }
            .padding(4.dp),
    ) {
        Box(Modifier.offset(x = x).size(24.dp).clip(CircleShape).background(knob))
    }
}

@Composable
fun SectionLabel(text: String, modifier: Modifier = Modifier) {
    Text(text, style = MaterialTheme.typography.labelMedium, color = Palette.TextTertiary, modifier = modifier.padding(horizontal = 6.dp))
}

@Composable
fun AppIcon(bitmap: ImageBitmap?, size: Dp = 44.dp, modifier: Modifier = Modifier) {
    val shape = RoundedCornerShape(size * 0.3f)
    Box(modifier.size(size).clip(shape).background(Palette.Tile).border(1.dp, Palette.Hairline, shape), contentAlignment = Alignment.Center) {
        if (bitmap != null) {
            androidx.compose.foundation.Image(bitmap, null, Modifier.fillMaxSize().padding(size * 0.08f).clip(RoundedCornerShape(size * 0.24f)))
        }
    }
}

@Composable
fun HairlineDivider(modifier: Modifier = Modifier) {
    Canvas(modifier.fillMaxWidth().height(1.dp)) { drawRect(Palette.Hairline) }
}

@Composable
fun RowScope.Fill() = Spacer(Modifier.weight(1f))

@Composable
fun ColumnScope.Gap(h: Dp) = Spacer(Modifier.height(h))
