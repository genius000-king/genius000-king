package com.genius.appguard.ui.components

import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.spring
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectHorizontalDragGestures
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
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
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp
import com.genius.appguard.ui.theme.Palette

/** Section title: small, quiet, with breathing room above. */
@Composable
fun SectionTitle(text: String, modifier: Modifier = Modifier) {
    Text(text, style = MaterialTheme.typography.labelLarge, color = Palette.TextTertiary, modifier = modifier.padding(top = 28.dp, bottom = 12.dp))
}

/** Thin slider: 4dp hairline track, ivory fill, round knob. Fills from the reading start. */
@Composable
fun ThinSlider(value: Float, onValueChange: (Float) -> Unit, modifier: Modifier = Modifier, steps: Int = 0) {
    val rtl = LocalLayoutDirection.current == LayoutDirection.Rtl
    val current by rememberUpdatedState(onValueChange)
    val v by animateFloatAsState(value.coerceIn(0f, 1f), spring(stiffness = 1200f), label = "thin")
    BoxWithConstraints(modifier.fillMaxWidth().height(36.dp)) {
        val widthPx = constraints.maxWidth.toFloat()
        val trackWidth = maxWidth
        fun at(x: Float): Float {
            val f = (x / widthPx).coerceIn(0f, 1f).let { if (rtl) 1f - it else it }
            return if (steps > 0) Math.round(f * steps) / steps.toFloat() else f
        }
        Box(
            Modifier.fillMaxWidth().height(36.dp)
                .pointerInput(widthPx, rtl) { detectTapGestures { current(at(it.x)) } }
                .pointerInput(widthPx, rtl) { detectHorizontalDragGestures { c, _ -> c.consume(); current(at(c.position.x)) } },
            contentAlignment = Alignment.CenterStart,
        ) {
            Box(Modifier.fillMaxWidth().height(4.dp).clip(CircleShape).background(Color(0xFF2C2C2C)))
            Box(Modifier.fillMaxWidth(v.coerceAtLeast(0.001f)).height(4.dp).clip(CircleShape).background(Palette.Ivory))
            Box(Modifier.offset(x = (trackWidth - 20.dp) * v).size(20.dp).clip(CircleShape).background(Palette.Ivory))
        }
    }
}

/** Labelled slider row: label and value on one line, thin slider under it. */
@Composable
fun SliderRow(label: String, valueText: String, value: Float, onValueChange: (Float) -> Unit, steps: Int = 0) {
    Column(Modifier.fillMaxWidth().padding(vertical = 6.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text(label, style = MaterialTheme.typography.bodyLarge, color = Palette.TextPrimary, modifier = Modifier.weight(1f))
            Text(valueText, style = MaterialTheme.typography.bodyMedium, color = Palette.TextSecondary)
        }
        ThinSlider(value, onValueChange, steps = steps)
    }
}

/** Plain text field on a soft filled background — no box-in-box, no floating label. */
@Composable
fun PlainField(value: String, onValueChange: (String) -> Unit, placeholder: String, modifier: Modifier = Modifier, singleLine: Boolean = true, textStyle: TextStyle? = null) {
    val style = textStyle ?: MaterialTheme.typography.bodyLarge
    Box(
        modifier.fillMaxWidth().clip(RoundedCornerShape(18.dp)).background(Color(0x0DFFFFFF)).padding(horizontal = 18.dp, vertical = 15.dp),
    ) {
        if (value.isEmpty()) Text(placeholder, style = style, color = Palette.TextTertiary)
        BasicTextField(
            value, onValueChange, singleLine = singleLine,
            textStyle = style.copy(color = Palette.TextPrimary),
            cursorBrush = SolidColor(Palette.Ivory), modifier = Modifier.fillMaxWidth(),
        )
    }
}

/** Plain row: title (+ optional hint) and a switch. */
@Composable
fun SwitchRow(title: String, checked: Boolean, onCheckedChange: (Boolean) -> Unit, modifier: Modifier = Modifier, subtitle: String? = null) {
    Row(
        modifier.fillMaxWidth().clickable(remember { MutableInteractionSource() }, indication = null) { onCheckedChange(!checked) }.padding(vertical = 12.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Column(Modifier.weight(1f)) {
            Text(title, style = MaterialTheme.typography.bodyLarge, color = Palette.TextPrimary)
            if (subtitle != null) Text(subtitle, style = MaterialTheme.typography.bodySmall, color = Palette.TextTertiary)
        }
        Spacer(Modifier.width(16.dp))
        GuardSwitch(checked, onCheckedChange)
    }
}

/** Text chip for a small set of options. Selected = ivory fill. */
@Composable
fun OptionChip(text: String, selected: Boolean, onClick: () -> Unit, modifier: Modifier = Modifier, leading: (@Composable (Color) -> Unit)? = null) {
    val bg by animateColorAsState(if (selected) Palette.Ivory else Color(0x0DFFFFFF), label = "chipBg")
    val fg by animateColorAsState(if (selected) Palette.OnIvory else Palette.TextPrimary, label = "chipFg")
    Row(
        modifier.height(44.dp).clip(CircleShape).background(bg).clickable(onClick = onClick).padding(horizontal = 16.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        if (leading != null) { leading(fg); Spacer(Modifier.width(8.dp)) }
        Text(text, style = MaterialTheme.typography.labelLarge, color = fg)
    }
}

@Composable
fun ColorDot(color: Color, selected: Boolean, onClick: () -> Unit) {
    val ring by animateFloatAsState(if (selected) 1f else 0f, label = "dot")
    Box(
        Modifier
            .size(40.dp)
            .clip(CircleShape)
            .border((ring * 2f).dp, Palette.Ivory, CircleShape)
            .clickable(onClick = onClick)
            .padding(6.dp)
            .clip(CircleShape)
            .background(color),
    )
}
