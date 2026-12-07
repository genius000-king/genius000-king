package app.hands.ui.screens

import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.focus.onFocusChanged
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextDirection
import androidx.compose.ui.unit.dp
import app.hands.R
import app.hands.core.Links
import app.hands.tunnel.TunnelProviders
import app.hands.ui.UiActions
import app.hands.ui.UiState
import app.hands.ui.components.CopyButton
import app.hands.ui.components.HandsIcons
import app.hands.ui.components.HandsToggle
import app.hands.ui.components.OutlinePill
import app.hands.ui.components.PillSegmented
import app.hands.ui.components.QrCode
import app.hands.ui.components.enter
import app.hands.ui.components.pressable
import app.hands.ui.theme.HandsColors
import app.hands.ui.theme.HandsShapes
import app.hands.ui.theme.HandsType
import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.ui.unit.sp
import app.hands.device.ScreenRecorder
import app.hands.ui.Formatters
import app.hands.ui.components.Collapsible
import app.hands.ui.components.shimmerAlpha
import app.hands.ui.theme.LocalMotionEnabled

/** Best link to hand out: the public URL when the tunnel is up, otherwise the LAN URL. */
fun UiState.bestUrl(): String? = remoteUrl ?: localUrl

/** Masked, single-line, copyable box. Copies [full] (never the masked text). */
@Composable
private fun CodeBox(display: String, full: String, actions: UiActions, modifier: Modifier = Modifier, lines: Int = 1) {
    Row(
        modifier
            .fillMaxWidth()
            .clip(HandsShapes.inner)
            .background(HandsColors.surfaceRaised)
            .border(1.dp, HandsColors.stroke, HandsShapes.inner)
            .padding(start = 14.dp, top = 6.dp, bottom = 6.dp, end = 6.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        Text(
            display,
            style = HandsType.mono.copy(fontSize = 12.5.sp, textDirection = TextDirection.Ltr),
            maxLines = lines, overflow = androidx.compose.ui.text.style.TextOverflow.Ellipsis,
            modifier = Modifier.weight(1f).padding(vertical = 4.dp),
        )
        CopyButton({ actions.copy(full) }, stringResource(R.string.link_copy), size = 40.dp)
    }
}

@Composable
fun ConnectSheetContent(state: UiState, actions: UiActions) {
    val url = state.bestUrl()
    Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(16.dp), horizontalAlignment = Alignment.CenterHorizontally) {
        if (url == null) {
            Text(stringResource(R.string.connect_no_link), style = HandsType.body.copy(color = HandsColors.textSecondary))
            return@Column
        }
        QrCode(url, size = 190.dp, modifier = Modifier.enter(0))
        CodeBox(Links.display(url), url, actions, Modifier.enter(1), lines = 2)
        val cmd = Links.claudeCode(url)
        Collapsible(stringResource(R.string.connect_claude_code), Modifier.enter(2)) {
            CodeBox(Links.claudeCode(Links.maskMiddle(url)), cmd, actions, lines = 3)
        }
        Text(stringResource(R.string.connect_mcp_note), style = HandsType.caption.copy(color = HandsColors.textSecondary), textAlign = TextAlign.Center, modifier = Modifier.enter(3))
        val live = Links.live(url.substringBefore("/mcp/"), state.settings.token)
        Box(Modifier.clip(HandsShapes.pill).pressable { actions.openLive(live) }.padding(horizontal = 14.dp, vertical = 8.dp).enter(4)) {
            Text(stringResource(R.string.connect_watch_live), style = HandsType.label.copy(color = HandsColors.textPrimary))
        }
    }
}

// ------------------------------------------------------------------ Activity (log) sheet

@Composable
fun LogSheetContent(state: UiState, actions: UiActions) {
    Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
        RecordCard(state, actions)
        if (state.events.isEmpty()) {
            val a = shimmerAlpha()
            Text(
                stringResource(R.string.live_empty),
                style = HandsType.caption.copy(color = HandsColors.textSecondary.copy(alpha = 0.6f + 0.4f * a)),
                textAlign = TextAlign.Center, modifier = Modifier.fillMaxWidth().padding(vertical = 28.dp),
            )
        } else state.events.take(40).forEach { e -> androidx.compose.runtime.key(e.id) { EventRow(e, compact = false) } }
    }
}

@Composable
@android.annotation.SuppressLint("UnusedContentLambdaTargetStateParameter")
private fun RecordCard(state: UiState, actions: UiActions) {
    val rec = state.recording
    val recording = rec is ScreenRecorder.State.Recording
    Row(
        Modifier
            .fillMaxWidth()
            .clip(HandsShapes.inner)
            .background(HandsColors.surfaceRaised)
            .border(1.dp, if (recording) HandsColors.danger.copy(alpha = 0.35f) else HandsColors.stroke, HandsShapes.inner)
            .padding(start = 16.dp, end = 10.dp, top = 8.dp, bottom = 8.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        Column(Modifier.weight(1f)) {
            Text(stringResource(R.string.record_title), style = HandsType.body.copy(fontWeight = FontWeight.SemiBold, fontSize = 15.sp), maxLines = 1)
            if (recording) {
                val tick by rememberNowMs() // ticks once a second; elapsed itself uses the monotonic clock
                Text(Formatters.uptime(tick.let { android.os.SystemClock.elapsedRealtime() - (rec as ScreenRecorder.State.Recording).startedAtElapsed }), style = HandsType.mono.copy(color = HandsColors.danger, fontSize = 12.5.sp))
            } else if (rec == ScreenRecorder.State.WaitingPermission) {
                Text(stringResource(R.string.record_waiting), style = HandsType.caption)
            } else if (state.hasLastVideo) {
                Box(Modifier.clip(HandsShapes.pill).pressable { actions.openLastVideo() }) { Text(stringResource(R.string.record_open), style = HandsType.caption.copy(color = HandsColors.textPrimary)) }
            }
        }
        if (rec != ScreenRecorder.State.WaitingPermission) AnimatedContent(
            recording, transitionSpec = { fadeIn(tween(180)) togetherWith fadeOut(tween(120)) }, label = "recBtn",
        ) { r ->
            Row(
                Modifier
                    .height(44.dp)
                    .clip(HandsShapes.pill)
                    .border(1.dp, if (r) HandsColors.danger.copy(alpha = 0.6f) else HandsColors.strokeStrong, HandsShapes.pill)
                    .pressable(haptic = true) { if (r) actions.stopRecording() else actions.startRecording() }
                    .padding(horizontal = 18.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                RecDot(pulsing = r)
                Text(stringResource(if (r) R.string.record_stop else R.string.record_start), style = HandsType.label.copy(color = HandsColors.textPrimary, fontWeight = FontWeight.SemiBold, fontSize = 14.sp), maxLines = 1)
            }
        }
    }
}

@Composable
private fun RecDot(pulsing: Boolean) {
    val a = if (pulsing && LocalMotionEnabled.current) rememberInfiniteTransition(label = "rec").animateFloat(
        0.35f, 1f, infiniteRepeatable(tween(800, easing = LinearEasing), RepeatMode.Reverse), label = "recA",
    ).value else 1f
    Box(Modifier.size(9.dp).background(HandsColors.danger.copy(alpha = a), CircleShape))
}

// ------------------------------------------------------------------ Settings

@Composable
fun SettingRow(title: String, sub: String? = null, trailing: @Composable () -> Unit) {
    Row(Modifier.fillMaxWidth().padding(vertical = 6.dp), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
        Column(Modifier.weight(1f)) {
            Text(title, style = HandsType.body.copy(fontWeight = FontWeight.Medium))
            if (sub != null) Text(sub, style = HandsType.caption)
        }
        trailing()
    }
}

@Composable
fun SettingBlock(title: String, content: @Composable () -> Unit) {
    Column(Modifier.fillMaxWidth().padding(vertical = 6.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Text(title, style = HandsType.body.copy(fontWeight = FontWeight.Medium))
        content()
    }
}

@Composable
fun PortField(port: Int, onCommit: (Int) -> Unit) {
    var text by remember(port) { mutableStateOf(port.toString()) }
    var focused by remember { mutableStateOf(false) }
    fun commit() { text.toIntOrNull()?.takeIf { it in 1024..65535 }?.let(onCommit) ?: run { text = port.toString() } }
    Box(
        Modifier
            .clip(HandsShapes.pill)
            .background(HandsColors.surfaceRaised)
            .border(1.dp, if (focused) HandsColors.strokeStrong else HandsColors.stroke, HandsShapes.pill)
            .padding(horizontal = 18.dp, vertical = 10.dp),
    ) {
        BasicTextField(
            text, { v -> text = v.filter(Char::isDigit).take(5) },
            singleLine = true,
            textStyle = HandsType.mono.copy(fontSize = androidx.compose.ui.unit.TextUnit(15f, androidx.compose.ui.unit.TextUnitType.Sp), textAlign = TextAlign.Center),
            cursorBrush = SolidColor(HandsColors.pill),
            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number, imeAction = ImeAction.Done),
            keyboardActions = KeyboardActions(onDone = { commit() }),
            modifier = Modifier.size(width = 64.dp, height = 22.dp).onFocusChanged { if (focused && !it.isFocused) commit(); focused = it.isFocused },
        )
    }
}
