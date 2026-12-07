package com.genius.appguard.service.picker

import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.spring
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.slideInVertically
import androidx.compose.animation.slideOutVertically
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectDragGestures
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Close
import androidx.compose.material.icons.filled.KeyboardArrowDown
import androidx.compose.material.icons.filled.KeyboardArrowUp
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.BlendMode
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.CompositingStrategy
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.layout.onGloballyPositioned
import androidx.compose.ui.platform.LocalView
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.dp
import com.genius.appguard.domain.matching.NodeSnapshot
import kotlinx.coroutines.launch
import com.genius.appguard.domain.matching.PickerHitTest
import com.genius.appguard.ui.components.CircleIconButton
import com.genius.appguard.ui.components.GhostPillButton
import com.genius.appguard.ui.components.LiveDot
import com.genius.appguard.ui.components.PrimaryPillButton
import com.genius.appguard.ui.theme.Palette

/** Floating capsule shown over the target app while the user navigates to the right screen. */
@Composable
internal fun PickCapsule(appLabel: String, onSelect: () -> Unit, onCancel: () -> Unit, onDrag: (Float) -> Unit) {
    val pulse = rememberInfiniteTransition(label = "capsule")
    val dot by pulse.animateFloat(0.35f, 1f, infiniteRepeatable(tween(900, easing = FastOutSlowInEasing), RepeatMode.Reverse), label = "dot")
    Row(
        Modifier
            .padding(12.dp)
            .shadow(28.dp, CircleShape, ambientColor = Color.Black, spotColor = Color.Black)
            .clip(CircleShape)
            .background(Color(0xF2181818))
            .border(1.dp, Palette.HairlineStrong, CircleShape)
            .pointerInput(Unit) { detectDragGestures { change, drag -> change.consume(); onDrag(drag.y) } }
            .padding(start = 18.dp, end = 6.dp, top = 6.dp, bottom = 6.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        LiveDot(Palette.Danger.copy(alpha = dot))
        Spacer(Modifier.width(10.dp))
        Column {
            Text("AppGuard", style = MaterialTheme.typography.labelMedium, color = Palette.TextSecondary)
            Text("افتح الشاشة ثم اضغط تحديد", style = MaterialTheme.typography.labelLarge, color = Palette.TextPrimary, maxLines = 1)
        }
        Spacer(Modifier.width(14.dp))
        Box(
            Modifier.height(44.dp).clip(CircleShape).background(Palette.Ivory).clickable(onClick = onSelect).padding(horizontal = 18.dp),
            contentAlignment = Alignment.Center,
        ) { Text("تحديد", style = MaterialTheme.typography.labelLarge, color = Palette.OnIvory) }
        Spacer(Modifier.width(6.dp))
        CircleIconButton(Icons.Filled.Close, "إلغاء", onCancel, size = 44.dp)
    }
}

/**
 * Full-screen element selector drawn over a frozen snapshot of the target app.
 * Every tap is intercepted here: the app underneath is never touched while picking.
 */
@Composable
internal fun PickerOverlay(session: PickerSession, onConfirm: (NodeSnapshot) -> Unit, onCancel: () -> Unit) {
    val view = LocalView.current
    var origin by remember { mutableStateOf(IntOffset.Zero) }
    var result by remember { mutableStateOf<PickerHitTest.Result?>(null) }
    val screenArea = session.screenWidth.toLong() * session.screenHeight
    val interactive = remember(session) { session.nodes.filter { it.isInteractive } }

    // Animated highlight rectangle (screen coordinates).
    val l = remember { Animatable(0f) }; val t = remember { Animatable(0f) }
    val r = remember { Animatable(0f) }; val b = remember { Animatable(0f) }
    val selected = result?.selected
    LaunchedEffect(selected) {
        val s = selected ?: return@LaunchedEffect
        val spec = spring<Float>(dampingRatio = 0.78f, stiffness = 420f)
        if (l.value == 0f && r.value == 0f) {
            l.snapTo(s.bounds.left.toFloat()); t.snapTo(s.bounds.top.toFloat()); r.snapTo(s.bounds.right.toFloat()); b.snapTo(s.bounds.bottom.toFloat())
        } else {
            kotlinx.coroutines.coroutineScope {
                launch { l.animateTo(s.bounds.left.toFloat(), spec) }
                launch { t.animateTo(s.bounds.top.toFloat(), spec) }
                launch { r.animateTo(s.bounds.right.toFloat(), spec) }
                launch { b.animateTo(s.bounds.bottom.toFloat(), spec) }
            }
        }
    }
    val breathe = rememberInfiniteTransition(label = "sel").animateFloat(0.55f, 1f, infiniteRepeatable(tween(1100), RepeatMode.Reverse), label = "a")

    Box(
        Modifier
            .fillMaxSize()
            .onGloballyPositioned {
                val loc = IntArray(2); view.getLocationOnScreen(loc); origin = IntOffset(loc[0], loc[1])
            }
            .pointerInput(session) {
                detectTapGestures { p ->
                    val x = p.x.toInt() + origin.x
                    val y = p.y.toInt() + origin.y
                    result = PickerHitTest.hit(session.nodes, x, y, screenArea) ?: result
                }
            },
    ) {
        Canvas(Modifier.fillMaxSize().graphicsLayer(compositingStrategy = CompositingStrategy.Offscreen)) {
            val ox = origin.x.toFloat(); val oy = origin.y.toFloat()
            drawRect(Color.Black.copy(alpha = if (selected != null) 0.62f else 0.38f))
            // Faint outline of everything the user can pick.
            if (selected == null) {
                for (n in interactive) {
                    drawRoundRect(
                        Color.White.copy(alpha = 0.28f),
                        topLeft = Offset(n.bounds.left - ox, n.bounds.top - oy),
                        size = Size(n.bounds.width.toFloat(), n.bounds.height.toFloat()),
                        cornerRadius = CornerRadius(10.dp.toPx()),
                        style = Stroke(1.dp.toPx()),
                    )
                }
            } else {
                val tl = Offset(l.value - ox, t.value - oy)
                val sz = Size(r.value - l.value, b.value - t.value)
                val cr = CornerRadius(12.dp.toPx())
                drawRoundRect(Color.Transparent, tl, sz, cr, blendMode = BlendMode.Clear)
                drawRoundRect(Palette.Danger.copy(alpha = 0.18f), tl, sz, cr)
                drawRoundRect(Palette.Ivory.copy(alpha = breathe.value), tl, sz, cr, style = Stroke(2.dp.toPx()))
                // Corner brackets
                val len = minOf(18.dp.toPx(), sz.width / 3f, sz.height / 3f)
                val w = 3.5.dp.toPx(); val o = 5.dp.toPx()
                val x0 = tl.x - o; val y0 = tl.y - o; val x1 = tl.x + sz.width + o; val y1 = tl.y + sz.height + o
                fun br(a: Offset, bb: Offset) = drawLine(Palette.Ivory, a, bb, w, StrokeCap.Round)
                br(Offset(x0, y0), Offset(x0 + len, y0)); br(Offset(x0, y0), Offset(x0, y0 + len))
                br(Offset(x1, y0), Offset(x1 - len, y0)); br(Offset(x1, y0), Offset(x1, y0 + len))
                br(Offset(x0, y1), Offset(x0 + len, y1)); br(Offset(x0, y1), Offset(x0, y1 - len))
                br(Offset(x1, y1), Offset(x1 - len, y1)); br(Offset(x1, y1), Offset(x1, y1 - len))
            }
        }

        // Put the panel on the half of the screen that does not hide the selection.
        val panelAtTop = selected != null && selected.bounds.centerY > session.screenHeight * 0.55f
        AnimatedContent(
            targetState = selected == null,
            transitionSpec = { (fadeIn(tween(220)) + slideInVertically { it / 4 }) togetherWith fadeOut(tween(150)) },
            modifier = Modifier.align(if (panelAtTop) Alignment.TopCenter else Alignment.BottomCenter),
            label = "panel",
        ) { idle ->
            Box(Modifier.fillMaxWidth().statusBarsPadding().navigationBarsPadding().padding(16.dp)) {
                if (idle) HintPanel(session.appLabel, onCancel)
                else result?.let { res ->
                    SelectionPanel(
                        res = res,
                        onGrow = { result = res.grow() },
                        onShrink = { result = res.shrink() },
                        onConfirm = { onConfirm(res.selected) },
                        onReset = { result = null },
                        onCancel = onCancel,
                    )
                }
            }
        }
    }
}

private val PanelShape = RoundedCornerShape(30.dp)

@Composable
private fun Panel(content: @Composable () -> Unit) {
    Column(
        Modifier
            .fillMaxWidth()
            .shadow(30.dp, PanelShape, ambientColor = Color.Black, spotColor = Color.Black)
            .clip(PanelShape)
            .background(Color(0xF51A1A1A))
            .border(1.dp, Palette.Hairline, PanelShape)
            // Swallow taps on the panel so they don't select what is underneath.
            .clickable(remember { MutableInteractionSource() }, indication = null) {}
            .padding(20.dp),
    ) { content() }
}

@Composable
private fun HintPanel(appLabel: String, onCancel: () -> Unit) = Panel {
    Row(verticalAlignment = Alignment.CenterVertically) {
        Column(Modifier.weight(1f)) {
            Text("اختر العنصر", style = MaterialTheme.typography.titleLarge, color = Palette.TextPrimary)
            Spacer(Modifier.height(4.dp))
            Text("اضغط على الزر أو الأيقونة التي تريد حظرها في $appLabel", style = MaterialTheme.typography.bodyMedium, color = Palette.TextSecondary)
        }
        Spacer(Modifier.width(12.dp))
        CircleIconButton(Icons.Filled.Close, "إلغاء", onCancel)
    }
}

@Composable
private fun SelectionPanel(
    res: PickerHitTest.Result,
    onGrow: () -> Unit,
    onShrink: () -> Unit,
    onConfirm: () -> Unit,
    onReset: () -> Unit,
    onCancel: () -> Unit,
) = Panel {
    val node = res.selected
    Row(verticalAlignment = Alignment.CenterVertically) {
        Column(Modifier.weight(1f)) {
            Text(node.label ?: "عنصر بدون اسم", style = MaterialTheme.typography.titleLarge, color = Palette.TextPrimary, maxLines = 1, overflow = TextOverflow.Ellipsis)
            Spacer(Modifier.height(2.dp))
            Text(
                listOfNotNull(node.className?.substringAfterLast('.'), node.viewId?.substringAfter(":id/")).joinToString(" · "),
                style = MaterialTheme.typography.bodySmall.copy(fontFamily = FontFamily.Monospace),
                color = Palette.TextTertiary, maxLines = 1, overflow = TextOverflow.Ellipsis,
            )
        }
        Spacer(Modifier.width(12.dp))
        CircleIconButton(Icons.Filled.Close, "إلغاء", onCancel)
    }
    Spacer(Modifier.height(16.dp))
    Row(horizontalArrangement = Arrangement.spacedBy(10.dp), verticalAlignment = Alignment.CenterVertically) {
        StepChip("أكبر", Icons.Filled.KeyboardArrowUp, res.canGrow(), onGrow, Modifier.weight(1f))
        StepChip("أصغر", Icons.Filled.KeyboardArrowDown, res.canShrink(), onShrink, Modifier.weight(1f))
        StepChip("إعادة", null, true, onReset, Modifier.weight(1f))
    }
    Spacer(Modifier.height(14.dp))
    Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
        PrimaryPillButton("حظر هذا العنصر", onConfirm, Modifier.weight(1f))
    }
    AnimatedVisibility(!node.isInteractive, enter = fadeIn(), exit = fadeOut()) {
        Text(
            "تنبيه: هذا العنصر غير قابل للضغط بذاته — جرّب «أكبر» للوصول للزر الحقيقي.",
            style = MaterialTheme.typography.bodySmall, color = Palette.Amber, modifier = Modifier.padding(top = 12.dp),
        )
    }
}

@Composable
private fun StepChip(text: String, icon: androidx.compose.ui.graphics.vector.ImageVector?, enabled: Boolean, onClick: () -> Unit, modifier: Modifier) {
    Row(
        modifier
            .height(46.dp)
            .clip(CircleShape)
            .border(1.dp, if (enabled) Palette.HairlineStrong else Palette.Hairline, CircleShape)
            .clickable(enabled = enabled, onClick = onClick)
            .padding(horizontal = 12.dp),
        horizontalArrangement = Arrangement.Center,
        verticalAlignment = Alignment.CenterVertically,
    ) {
        val c = if (enabled) Palette.TextPrimary else Palette.TextTertiary
        if (icon != null) { Icon(icon, null, tint = c, modifier = Modifier.size(18.dp)); Spacer(Modifier.width(4.dp)) }
        Text(text, style = MaterialTheme.typography.labelLarge, color = c)
    }
}
