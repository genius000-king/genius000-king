package app.hands.ui.components

import android.os.Build
import androidx.activity.compose.BackHandler
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.spring
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectVerticalDragGestures
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxScope
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.navigationBars
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.statusBars
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.BlurEffect
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.TileMode
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.unit.dp
import app.hands.ui.theme.HandsColors
import app.hands.ui.theme.HandsShapes
import app.hands.ui.theme.HandsType
import app.hands.ui.theme.LocalMotionEnabled
import kotlinx.coroutines.launch

/**
 * Wraps the screen behind a sheet: while [progress] goes 0 -> 1 the content scales to 0.96 and blurs
 * (RenderEffect on API 31+; a stronger scrim on API 30). Values are read inside graphicsLayer, so
 * nothing recomposes per frame.
 */
@Composable
fun SheetBackdrop(progress: () -> Float, modifier: Modifier = Modifier, content: @Composable BoxScope.() -> Unit) {
    val density = LocalDensity.current.density
    val canBlur = Build.VERSION.SDK_INT >= 31
    Box(
        modifier
            .fillMaxSize()
            .graphicsLayer {
                val p = progress()
                val s = 1f - 0.04f * p
                scaleX = s; scaleY = s
                if (canBlur && p > 0.01f) {
                    val r = 24f * density * p
                    renderEffect = BlurEffect(r, r, TileMode.Decal)
                } else renderEffect = null
            },
        content = content,
    )
}

/** Floating, rounded sheet (12dp side margin) with drag handle, title on the start side and a close circle on the end. */
@Composable
fun BoxScope.HandsSheet(
    visible: Boolean,
    title: String,
    onDismiss: () -> Unit,
    onProgress: (Float) -> Unit,
    modifier: Modifier = Modifier,
    maxHeightFraction: Float = 0.88f,
    content: @Composable () -> Unit,
) {
    val motion = LocalMotionEnabled.current
    val p = remember { Animatable(0f) }
    var composed by remember { mutableStateOf(false) }
    var drag by remember { mutableStateOf(0f) }
    val scope = rememberCoroutineScope()
    LaunchedEffect(visible) {
        if (visible) {
            composed = true
            if (motion) p.animateTo(1f, spring(0.86f, 360f)) else p.snapTo(1f)
        } else {
            if (motion) p.animateTo(0f, spring(1f, 420f)) else p.snapTo(0f)
            composed = false
            drag = 0f
        }
    }
    LaunchedEffect(Unit) { androidx.compose.runtime.snapshotFlow { p.value }.collect { onProgress(it) } }
    if (!composed) return
    if (visible) BackHandler(onBack = onDismiss)

    // scrim
    Box(
        Modifier
            .matchParentSize()
            .graphicsLayer { alpha = p.value.coerceIn(0f, 1f) }
            .background(Color.Black.copy(alpha = if (Build.VERSION.SDK_INT >= 31) 0.45f else 0.7f))
            .clickable(interactionSource = remember { MutableInteractionSource() }, indication = null, onClick = onDismiss),
    )
    val heightPx = with(LocalDensity.current) { 700.dp.toPx() }
    Column(
        modifier
            .align(Alignment.BottomCenter)
            .windowInsetsPadding(WindowInsets.statusBars)
            .windowInsetsPadding(WindowInsets.navigationBars)
            .padding(horizontal = 12.dp, vertical = 12.dp)
            .graphicsLayer {
                translationY = (1f - p.value) * heightPx + drag.coerceAtLeast(0f)
                alpha = p.value.coerceIn(0f, 1f)
            }
            .fillMaxWidth()
            .heightIn(max = (androidx.compose.ui.platform.LocalConfiguration.current.screenHeightDp * maxHeightFraction).dp)
            .clip(HandsShapes.sheet)
            .background(Color(0xFF161617))
            .border(1.dp, HandsColors.stroke, HandsShapes.sheet),
    ) {
        // drag area: handle + header
        Column(
            Modifier.pointerInput(Unit) {
                detectVerticalDragGestures(
                    onDragEnd = { if (drag > 140.dp.toPx()) onDismiss() else scope.launch { androidx.compose.animation.core.animate(drag, 0f, animationSpec = spring(0.8f, 400f)) { v, _ -> drag = v } } },
                    onDragCancel = { drag = 0f },
                ) { _, dy -> drag = (drag + dy).coerceAtLeast(-20f) }
            },
        ) {
            Box(Modifier.fillMaxWidth().padding(top = 10.dp), contentAlignment = Alignment.Center) {
                Box(Modifier.width(44.dp).height(4.dp).clip(RoundedCornerShape(2.dp)).background(Color.White.copy(alpha = 0.16f)))
            }
            Row(
                Modifier.fillMaxWidth().padding(start = 22.dp, end = 16.dp, top = 12.dp, bottom = 8.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween,
            ) {
                Text(title, style = HandsType.headline, modifier = Modifier.weight(1f))
                CircleIconButton(HandsIcons.Close, androidx.compose.ui.res.stringResource(app.hands.R.string.close), onDismiss, size = 48.dp)
            }
        }
        Column(
            Modifier
                .weight(1f, fill = false)
                .verticalScroll(rememberScrollState())
                .padding(start = 20.dp, end = 20.dp, bottom = 22.dp, top = 4.dp),
        ) { content() }
    }
}
