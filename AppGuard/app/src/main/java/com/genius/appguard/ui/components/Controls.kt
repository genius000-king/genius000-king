package com.genius.appguard.ui.components

import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.spring
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.gestures.detectHorizontalDragGestures
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp
import com.genius.appguard.ui.theme.Palette

private val FieldShape = RoundedCornerShape(26.dp)

/**
 * Slider in the reference's style: a thick track, the filled part in ivory and a slim
 * vertical bar as the thumb. Fills from the reading start (right in Arabic).
 */
@Composable
fun GuardSlider(
    label: String,
    valueText: String,
    value: Float,
    onValueChange: (Float) -> Unit,
    modifier: Modifier = Modifier,
    steps: Int = 0,
) {
    val rtl = LocalLayoutDirection.current == LayoutDirection.Rtl
    val current by rememberUpdatedState(onValueChange)
    val animated by animateFloatAsState(value.coerceIn(0f, 1f), spring(stiffness = 900f), label = "slider")
    Column(
        modifier
            .clip(FieldShape)
            .background(Palette.Tile)
            .border(1.dp, Palette.Hairline, FieldShape)
            .padding(horizontal = 22.dp, vertical = 18.dp),
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text(label, style = MaterialTheme.typography.titleSmall, color = Palette.TextPrimary, modifier = Modifier.weight(1f))
            Text(valueText, style = MaterialTheme.typography.titleSmall, color = Palette.TextSecondary)
        }
        Spacer(Modifier.height(14.dp))
        BoxWithConstraints(Modifier.fillMaxWidth().height(40.dp)) {
            val widthPx = constraints.maxWidth.toFloat()
            val trackWidth = maxWidth
            fun fractionAt(x: Float): Float {
                val f = (x / widthPx).coerceIn(0f, 1f)
                val dir = if (rtl) 1f - f else f
                return if (steps > 0) (Math.round(dir * steps) / steps.toFloat()) else dir
            }
            Box(
                Modifier
                    .fillMaxWidth()
                    .fillMaxHeight()
                    .pointerInput(widthPx, rtl) { detectTapGestures { current(fractionAt(it.x)) } }
                    .pointerInput(widthPx, rtl) {
                        detectHorizontalDragGestures { change, _ -> change.consume(); current(fractionAt(change.position.x)) }
                    },
                contentAlignment = Alignment.CenterStart,
            ) {
                // Track (start-anchored automatically by RTL layout)
                Box(Modifier.fillMaxWidth().height(36.dp).clip(CircleShape).background(androidx.compose.ui.graphics.Color(0xFF262626)))
                Box(Modifier.fillMaxWidth(animated.coerceAtLeast(0.001f)).height(36.dp).clip(CircleShape).background(Palette.Ivory))
                Box(
                    Modifier
                        .offset(x = trackWidth * animated - 3.dp)
                        .width(5.dp)
                        .height(40.dp)
                        .clip(CircleShape)
                        .background(Palette.Ivory)
                        .border(1.dp, Palette.Canvas, CircleShape),
                )
            }
        }
    }
}

/** Multiline / single-line field inside a tile with an inline label (like "تعليمات النموذج"). */
@Composable
fun GuardTextField(
    label: String,
    value: String,
    onValueChange: (String) -> Unit,
    modifier: Modifier = Modifier,
    singleLine: Boolean = true,
    placeholder: String = "",
) {
    Column(
        modifier
            .clip(FieldShape)
            .background(Palette.Tile)
            .border(1.dp, Palette.Hairline, FieldShape)
            .padding(horizontal = 22.dp, vertical = 16.dp),
    ) {
        Text(label, style = MaterialTheme.typography.labelMedium, color = Palette.TextTertiary)
        Spacer(Modifier.height(6.dp))
        Box {
            if (value.isEmpty()) Text(placeholder, style = MaterialTheme.typography.bodyLarge, color = Palette.TextTertiary)
            BasicTextField(
                value = value,
                onValueChange = onValueChange,
                singleLine = singleLine,
                minLines = if (singleLine) 1 else 2,
                textStyle = MaterialTheme.typography.bodyLarge.copy(color = Palette.TextPrimary),
                cursorBrush = SolidColor(Palette.Ivory),
                modifier = Modifier.fillMaxWidth(),
            )
        }
    }
}

/** "Label ........ switch" row with optional explanation underneath. */
@Composable
fun SwitchRow(title: String, checked: Boolean, onCheckedChange: (Boolean) -> Unit, modifier: Modifier = Modifier, subtitle: String? = null) {
    Row(modifier.fillMaxWidth().padding(vertical = 6.dp, horizontal = 4.dp), verticalAlignment = Alignment.CenterVertically) {
        Column(Modifier.weight(1f)) {
            Text(title, style = MaterialTheme.typography.titleMedium, color = Palette.TextPrimary)
            if (subtitle != null) Text(subtitle, style = MaterialTheme.typography.bodySmall, color = Palette.TextSecondary)
        }
        Spacer(Modifier.width(16.dp))
        GuardSwitch(checked, onCheckedChange)
    }
}

@Composable
fun SelectableTile(selected: Boolean, onClick: () -> Unit, modifier: Modifier = Modifier, content: @Composable () -> Unit) {
    val shape = RoundedCornerShape(22.dp)
    val border by animateFloatAsState(if (selected) 1f else 0f, label = "tileSel")
    Box(
        modifier
            .clip(shape)
            .background(if (selected) androidx.compose.ui.graphics.Color(0xFF222222) else Palette.Tile)
            .border(1.dp, if (border > 0.5f) Palette.Ivory.copy(alpha = 0.7f) else Palette.Hairline, shape)
            .pointerInput(onClick) { detectTapGestures { onClick() } }
            .padding(vertical = 16.dp),
        contentAlignment = Alignment.Center,
    ) { content() }
}

@Composable
fun ColorDot(color: androidx.compose.ui.graphics.Color, selected: Boolean, onClick: () -> Unit) {
    val ring by animateFloatAsState(if (selected) 1f else 0f, label = "dot")
    Box(
        Modifier
            .size(44.dp)
            .clip(CircleShape)
            .border((1 + ring * 1.5f).dp, if (selected) Palette.Ivory else Palette.Hairline, CircleShape)
            .pointerInput(onClick) { detectTapGestures { onClick() } }
            .padding(7.dp)
            .clip(CircleShape)
            .background(color),
    )
}

@Composable
fun KeyValueRow(key: String, value: String, code: Boolean = false) {
    Row(Modifier.fillMaxWidth().padding(vertical = 4.dp), horizontalArrangement = Arrangement.SpaceBetween) {
        Text(key, style = MaterialTheme.typography.bodyMedium, color = Palette.TextSecondary)
        Spacer(Modifier.width(16.dp))
        Text(value, style = if (code) MaterialTheme.typography.bodyMedium.copy(fontFamily = androidx.compose.ui.text.font.FontFamily.Monospace) else MaterialTheme.typography.bodyMedium, color = Palette.TextPrimary, maxLines = 2)
    }
}
