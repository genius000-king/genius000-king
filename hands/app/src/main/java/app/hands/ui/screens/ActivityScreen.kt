package app.hands.ui.screens

import android.annotation.SuppressLint
import android.graphics.BitmapFactory
import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.spring
import androidx.compose.animation.core.tween
import androidx.compose.animation.expandVertically
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.shrinkVertically
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.Icon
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
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.graphics.lerp
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import app.hands.R
import app.hands.core.log.LogEvent
import app.hands.device.ScreenRecorder
import app.hands.ui.Formatters
import app.hands.ui.LocalNowOverride
import app.hands.ui.UiActions
import app.hands.ui.UiState
import app.hands.ui.components.GlassCard
import app.hands.ui.components.HandsIcons
import app.hands.ui.components.OutlinePill
import app.hands.ui.components.PrimaryPill
import app.hands.ui.components.enter
import app.hands.ui.components.pressable
import app.hands.ui.theme.HandsColors
import app.hands.ui.theme.HandsShapes
import app.hands.ui.theme.HandsType
import app.hands.ui.theme.LocalMotionEnabled

fun toolIcon(tool: String): ImageVector = when (tool) {
    "tap", "tap_element", "double_tap", "long_press" -> HandsIcons.Tap
    "swipe", "scroll" -> HandsIcons.Swipe
    "drag" -> HandsIcons.Drag
    "pinch" -> HandsIcons.Pinch
    "type_text" -> HandsIcons.Type
    "press_key" -> HandsIcons.Keyboard
    "screenshot" -> HandsIcons.Camera
    "get_ui_tree", "find_elements" -> HandsIcons.List
    "open_app", "list_apps", "current_app" -> HandsIcons.Apps
    "list_files", "file_info", "move_files", "copy_files", "make_dir", "delete_files" -> HandsIcons.Folder
    "wait" -> HandsIcons.Clock
    "set_clipboard" -> HandsIcons.Clipboard
    "start_recording", "stop_recording" -> HandsIcons.Record
    else -> HandsIcons.Info
}

@Composable
fun ActivityScreen(state: UiState, actions: UiActions, modifier: Modifier = Modifier) {
    LazyColumn(
        modifier.fillMaxSize(),
        contentPadding = androidx.compose.foundation.layout.PaddingValues(start = 20.dp, end = 20.dp, top = 8.dp, bottom = 32.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        item(key = "rec") { RecordCard(state, actions, Modifier.enter(0)) }
        if (state.events.isEmpty()) {
            item(key = "empty") { EmptyState(Modifier.fillParentMaxHeight(0.7f).fillMaxWidth()) }
        } else {
            items(state.events, key = { it.id }) { e ->
                EventRow(e, Modifier.animateItem())
            }
        }
    }
}

@Composable
@SuppressLint("UnusedContentLambdaTargetStateParameter")
private fun RecordCard(state: UiState, actions: UiActions, modifier: Modifier) {
    val rec = state.recording
    GlassCard(modifier.fillMaxWidth()) {
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(14.dp)) {
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                AnimatedContent(rec::class, transitionSpec = { fadeIn(tween(200)) togetherWith fadeOut(tween(120)) }, label = "recTitle") { _ ->
                    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        if (rec is ScreenRecorder.State.Recording) RecDot()
                        Text(
                            stringResource(when (rec) { is ScreenRecorder.State.Recording -> R.string.recording; ScreenRecorder.State.WaitingPermission -> R.string.record_waiting; else -> R.string.record_session }),
                            style = HandsType.body.copy(fontWeight = FontWeight.SemiBold),
                        )
                        if (rec is ScreenRecorder.State.Recording) {
                            val now by rememberNowMs()
                            Text(Formatters.uptime(now - rec.startedAtElapsedWall()), style = HandsType.mono.copy(color = HandsColors.textSecondary))
                        }
                    }
                }
                Text(stringResource(R.string.record_sub), style = HandsType.caption)
            }
            when (rec) {
                is ScreenRecorder.State.Recording -> OutlinePill(stringResource(R.string.record_stop), actions::stopRecording, tint = HandsColors.danger)
                ScreenRecorder.State.WaitingPermission -> Unit
                ScreenRecorder.State.Idle -> OutlinePill(stringResource(R.string.record_session), actions::startRecording, Modifier.heightIn(max = 48.dp))
            }
        }
        if (state.hasLastVideo && rec !is ScreenRecorder.State.Recording) {
            Box(Modifier.padding(top = 12.dp).clip(HandsShapes.pill).pressable { actions.openLastVideo() }.padding(vertical = 4.dp)) {
                Text(stringResource(R.string.record_open), style = HandsType.label.copy(color = HandsColors.textPrimary))
            }
        }
    }
}

/** The recorder stores a monotonic start; convert to the wall clock used by [rememberNowMs]. */
private fun ScreenRecorder.State.Recording.startedAtElapsedWall(): Long =
    System.currentTimeMillis() - (android.os.SystemClock.elapsedRealtime() - startedAtElapsed)

@Composable
private fun RecDot() {
    val a = if (LocalMotionEnabled.current) rememberInfiniteTransition(label = "rec").animateFloat(
        0.35f, 1f, infiniteRepeatable(tween(800, easing = LinearEasing), RepeatMode.Reverse), label = "recA",
    ).value else 1f
    Box(Modifier.size(10.dp).background(HandsColors.danger.copy(alpha = a), CircleShape))
}

@Composable
private fun EventRow(e: LogEvent, modifier: Modifier) {
    val ctx = LocalContext.current
    val motion = LocalMotionEnabled.current
    val nowOverride = LocalNowOverride.current
    val fresh = remember(e.id) { (nowOverride ?: System.currentTimeMillis()) - e.atMs < 2500 && nowOverride == null }
    val appear = remember(e.id) { Animatable(if (fresh && motion) 0f else 1f) }
    val glow = remember(e.id) { Animatable(if (fresh) 1f else 0f) }
    LaunchedEffect(e.id) {
        if (fresh && motion) appear.animateTo(1f, spring(0.78f, 360f))
        if (fresh) glow.animateTo(0f, tween(if (motion) 1600 else 0))
    }
    var open by remember(e.id) { mutableStateOf(false) }
    val thumb = remember(e.id) { e.thumbnail?.let { b -> runCatching { BitmapFactory.decodeByteArray(b, 0, b.size)?.asImageBitmap() }.getOrNull() } }
    val density = androidx.compose.ui.platform.LocalDensity.current.density
    val border = lerp(HandsColors.stroke, HandsColors.success.copy(alpha = 0.55f), glow.value)
    Column(
        modifier
            .fillMaxWidth()
            .graphicsLayer {
                val v = appear.value
                alpha = v.coerceIn(0f, 1f)
                translationY = -(1f - v) * 28f * density
            }
            .clip(HandsShapes.inner)
            .background(lerp(HandsColors.surface, Color(0xFF1F2420), glow.value * 0.6f))
            .border(1.dp, border, HandsShapes.inner)
            .let { if (thumb != null) it.pressable { open = !open } else it }
            .padding(14.dp),
    ) {
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            Box(Modifier.size(38.dp).clip(CircleShape).background(HandsColors.surfaceRaised).border(1.dp, HandsColors.stroke, CircleShape), contentAlignment = Alignment.Center) {
                Icon(toolIcon(e.tool), null, tint = HandsColors.textPrimary, modifier = Modifier.size(19.dp))
            }
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                Text(e.tool, style = HandsType.body.copy(fontWeight = FontWeight.SemiBold, fontSize = androidx.compose.ui.unit.TextUnit(15f, androidx.compose.ui.unit.TextUnitType.Sp)), maxLines = 1)
                if (e.summary.isNotEmpty()) Text(
                    e.summary, style = HandsType.mono.copy(color = HandsColors.textSecondary, fontSize = androidx.compose.ui.unit.TextUnit(12f, androidx.compose.ui.unit.TextUnitType.Sp), textDirection = androidx.compose.ui.text.style.TextDirection.Ltr),
                    maxLines = 1, overflow = TextOverflow.Ellipsis,
                )
                if (!e.ok && e.error != null) Text(e.error, style = HandsType.caption.copy(color = HandsColors.danger), maxLines = 2, overflow = TextOverflow.Ellipsis)
            }
            Column(horizontalAlignment = Alignment.End, verticalArrangement = Arrangement.spacedBy(4.dp)) {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    AgoText(e.atMs)
                    Box(Modifier.size(8.dp).background(if (e.ok) HandsColors.success else HandsColors.danger, CircleShape))
                }
                Text(Formatters.duration(ctx, e.durationMs), style = HandsType.caption.copy(color = HandsColors.textTertiary))
            }
        }
        if (thumb != null) AnimatedVisibility(
            open,
            enter = expandVertically(spring(0.85f, 380f)) + fadeIn(tween(200)),
            exit = shrinkVertically(tween(200)) + fadeOut(tween(120)),
        ) {
            Image(
                thumb, null, contentScale = ContentScale.Fit,
                modifier = Modifier.padding(top = 12.dp).fillMaxWidth().heightIn(max = 360.dp).clip(RoundedCornerShapeSmall).border(1.dp, HandsColors.stroke, RoundedCornerShapeSmall),
            )
        }
    }
}

private val RoundedCornerShapeSmall = androidx.compose.foundation.shape.RoundedCornerShape(16.dp)

@Composable
private fun AgoText(atMs: Long) {
    val ctx = LocalContext.current
    val now by rememberNowMs()
    Text(Formatters.ago(ctx, now - atMs), style = HandsType.caption)
}

/** Gentle hand + ripple illustration for the empty list. */
@Composable
private fun EmptyState(modifier: Modifier) {
    Column(modifier.enter(1), horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.Center) {
        val motion = LocalMotionEnabled.current
        val t = if (motion) rememberInfiniteTransition(label = "empty").animateFloat(0f, 1f, infiniteRepeatable(tween(3200, easing = LinearEasing)), label = "emptyT").value else 0.35f
        val bob = if (motion) rememberInfiniteTransition(label = "bob").animateFloat(-1f, 1f, infiniteRepeatable(tween(2400), RepeatMode.Reverse), label = "bobV").value else 0f
        Box(Modifier.size(180.dp), contentAlignment = Alignment.Center) {
            Canvas(Modifier.size(180.dp)) {
                val c = Offset(size.width / 2, size.height * 0.46f)
                for (k in 0..2) {
                    val p = (t + k / 3f) % 1f
                    drawCircle(HandsColors.pill.copy(alpha = 0.22f * (1f - p)), 18.dp.toPx() + 62.dp.toPx() * p, c, style = Stroke(1.5.dp.toPx()))
                }
                drawCircle(HandsColors.glowCool, 56.dp.toPx(), c)
            }
            Icon(HandsIcons.Hand, null, tint = HandsColors.textPrimary.copy(alpha = 0.9f), modifier = Modifier.size(44.dp).graphicsLayer { translationY = bob * 4.dp.toPx() })
        }
        Text(stringResource(R.string.activity_empty_title), style = HandsType.headline, textAlign = TextAlign.Center)
        Text(stringResource(R.string.activity_empty_sub), style = HandsType.caption, textAlign = TextAlign.Center, modifier = Modifier.padding(top = 6.dp, start = 24.dp, end = 24.dp))
    }
}
