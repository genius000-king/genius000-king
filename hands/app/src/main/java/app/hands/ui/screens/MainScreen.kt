package app.hands.ui.screens

import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.spring
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.scaleIn
import androidx.compose.animation.scaleOut
import androidx.compose.animation.slideInVertically
import androidx.compose.animation.slideOutVertically
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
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
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.TransformOrigin
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextDirection
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.lerp
import androidx.compose.ui.unit.sp
import app.hands.R
import app.hands.core.Links
import app.hands.mcp.ServerState
import app.hands.tunnel.TunnelState
import app.hands.ui.UiActions
import app.hands.ui.UiState
import app.hands.ui.components.CircleIconButton
import app.hands.ui.components.HandsIcons
import app.hands.ui.components.PillSegmented
import app.hands.ui.components.StatusDot
import app.hands.ui.components.TouchMark
import app.hands.ui.components.pressable
import app.hands.ui.components.shimmerAlpha
import app.hands.ui.theme.HandsColors
import app.hands.ui.theme.HandsShapes
import app.hands.ui.theme.HandsType
import app.hands.ui.theme.LocalMotionEnabled
import kotlinx.coroutines.delay

/**
 * One job: hand the AI a link. OFF = brand + one "Turn on" pill. ON = link ticket, activity ticker, one "Turn off"
 * pill. The two states are one layout driven by a single spring progress, so the mark travels up and shrinks, the
 * ticket rises out of the pill and the pill morphs from filled to outlined.
 */
@Composable
fun MainScreen(
    state: UiState,
    actions: UiActions,
    onSettings: () -> Unit,
    onLog: () -> Unit,
    modifier: Modifier = Modifier,
    initialCopied: Boolean = false,
) {
    val on = state.running || state.starting
    val p by animateFloatAsState(if (on) 1f else 0f, if (LocalMotionEnabled.current) spring(0.86f, 240f) else androidx.compose.animation.core.snap(), label = "mainOn")
    BoxWithConstraints(modifier.fillMaxSize().padding(horizontal = 20.dp)) {
        val h = maxHeight
        val markSize = lerp(96.dp, 54.dp, p)
        val markCy = lerp(h * 0.37f, 31.dp, p)

        // header: settings circle only
        CircleIconButton(HandsIcons.Sliders, stringResource(R.string.menu_cd), onSettings, size = 46.dp, modifier = Modifier.align(Alignment.TopEnd).padding(top = 8.dp))

        // the touch mark travels from the centre to the header row
        val live by animateFloatAsState(if (state.paused) 0f else 1f, tween(400), label = "live")
        Box(Modifier.align(Alignment.TopCenter).offset(y = markCy - markSize / 2).graphicsLayer { alpha = 0.4f + 0.6f * live }) {
            TouchMark(markSize, { p * live }, still = state.paused)
        }

        // OFF: brand + tagline under the mark
        Column(
            Modifier
                .align(Alignment.TopCenter)
                .offset(y = h * 0.37f + 48.dp + 22.dp)
                .graphicsLayer { alpha = (1f - p * 2.2f).coerceIn(0f, 1f); translationY = -p * 40.dp.toPx() },
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            Text(stringResource(R.string.app_name), style = HandsType.display, maxLines = 1)
            val err = (state.server as? ServerState.Error)?.message
            Text(
                if (err != null) stringResource(R.string.orb_error) else stringResource(R.string.app_tagline),
                style = HandsType.body.copy(color = if (err != null) HandsColors.danger else HandsColors.textSecondary),
                textAlign = TextAlign.Center,
            )
        }

        // ON: segmented, ticket, ticker
        if (p > 0.02f) Column(
            Modifier
                .align(Alignment.Center)
                .padding(top = 40.dp, bottom = 104.dp)
                .fillMaxWidth()
                .graphicsLayer {
                    alpha = ((p - 0.3f) / 0.7f).coerceIn(0f, 1f)
                    translationY = (1f - p) * 90.dp.toPx()
                    transformOrigin = TransformOrigin(0.5f, 1f)
                    val s = 0.94f + 0.06f * p
                    scaleX = s; scaleY = s
                },
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(14.dp),
        ) {
            PillSegmented(
                listOf(stringResource(R.string.seg_local), stringResource(R.string.seg_remote)),
                if (state.settings.remoteEnabled) 1 else 0, { actions.setRemote(it == 1) }, itemHeight = 40.dp,
            )
            val ticketH = 210.dp
            LinkTicket(state, actions, Modifier.fillMaxWidth().height(ticketH), initialCopied)
            Ticker(state, onLog, Modifier.fillMaxWidth())
        }

        // pinned bottom pill: "Turn on" (filled) morphs into "Pause" (outlined) / "Resume" (filled); "Stop completely" under it
        val mode = if (!on) 0 else if (state.paused) 2 else 1
        ModePill(
            mode, { when (mode) { 0 -> actions.toggleServer(true); 1 -> actions.setPaused(true); else -> actions.setPaused(false) } },
            Modifier.align(Alignment.BottomCenter).padding(bottom = lerp(24.dp, 64.dp, p)),
        )
        if (p > 0.02f) Box(
            Modifier.align(Alignment.BottomCenter).padding(bottom = 18.dp).height(40.dp).graphicsLayer { alpha = ((p - 0.4f) / 0.6f).coerceIn(0f, 1f) }
                .clip(HandsShapes.pill).pressable(onClick = { actions.toggleServer(false) }).padding(horizontal = 22.dp),
            contentAlignment = Alignment.Center,
        ) { Text(stringResource(R.string.action_full_stop), style = HandsType.label.copy(color = HandsColors.danger, fontSize = 15.sp), maxLines = 1) }
    }
}

@Composable
private fun ModePill(mode: Int, onClick: () -> Unit, modifier: Modifier) {
    val spring = spring<Color>(0.86f, 380f)
    val filled = mode != 1
    val fill by animateColorAsState(if (filled) HandsColors.pill else Color.Transparent, spring, label = "pillFill")
    val edge by animateColorAsState(if (filled) Color.Transparent else HandsColors.strokeStrong, spring, label = "pillEdge")
    Box(
        modifier
            .fillMaxWidth()
            .height(56.dp)
            .clip(HandsShapes.pill)
            .background(fill)
            .border(1.dp, edge, HandsShapes.pill)
            .pressable(haptic = true, onClick = onClick),
        contentAlignment = Alignment.Center,
    ) {
        AnimatedContent(mode, transitionSpec = { (fadeIn(tween(180)) + slideInVertically(spring(0.85f, 400f)) { it / 3 }) togetherWith (fadeOut(tween(100)) + slideOutVertically { -it / 3 }) }, label = "pillLabel") { m ->
            Text(
                stringResource(when (m) { 0 -> R.string.action_start; 1 -> R.string.action_pause; else -> R.string.action_resume }),
                style = HandsType.body.copy(fontWeight = FontWeight.SemiBold, color = if (m == 1) HandsColors.textPrimary else HandsColors.onPill),
            )
        }
    }
}

private sealed interface Ticket {
    data class Ready(val url: String) : Ticket
    data object Connecting : Ticket
    data class Failed(val reason: String) : Ticket
    data object NoWifi : Ticket
}

private fun ticketOf(state: UiState): Ticket {
    if (state.settings.remoteEnabled) {
        return when (state.tunnel) {
            is TunnelState.Connected -> state.remoteUrl?.let { Ticket.Ready(it) } ?: Ticket.Connecting
            is TunnelState.Failed -> Ticket.Failed((state.tunnel as TunnelState.Failed).message)
            else -> Ticket.Connecting
        }
    }
    return state.localUrl?.let { Ticket.Ready(it) } ?: Ticket.NoWifi
}

/** The whole card is the copy button. */
@Composable
private fun LinkTicket(state: UiState, actions: UiActions, modifier: Modifier, initialCopied: Boolean) {
    val t = ticketOf(state)
    var done by remember { mutableStateOf(initialCopied) }
    LaunchedEffect(done) { if (done) { delay(1500); done = false } }
    val border by animateColorAsState(if (done) HandsColors.success.copy(alpha = 0.8f) else HandsColors.stroke, tween(260), label = "ticketBorder")
    val wash by animateColorAsState(if (done) Color(0xFF17241C) else HandsColors.surface, tween(260), label = "ticketWash")
    Column(
        modifier
            .clip(HandsShapes.card)
            .background(wash)
            .border(1.dp, border, HandsShapes.card)
            .pressable(haptic = true) {
                when (t) {
                    is Ticket.Ready -> { actions.copy(t.url); done = true }
                    is Ticket.Failed -> actions.retryTunnel()
                    else -> Unit
                }
            }
            .padding(24.dp),
        verticalArrangement = Arrangement.SpaceBetween,
    ) {
        Text(stringResource(R.string.ticket_label), style = HandsType.label.copy(fontSize = 14.sp))
        Box(Modifier.fillMaxWidth().weight(1f), contentAlignment = Alignment.Center) {
            val mono = HandsType.mono.copy(fontSize = 19.sp, lineHeight = 28.sp, textDirection = TextDirection.Ltr, textAlign = TextAlign.Center)
            AnimatedContent(t, transitionSpec = { fadeIn(tween(220)) togetherWith fadeOut(tween(120)) }, label = "ticketBody") { v ->
                when (v) {
                    is Ticket.Ready -> Text(Links.display(v.url), style = mono, maxLines = 2, overflow = TextOverflow.Ellipsis)
                    Ticket.Connecting -> {
                        val a = shimmerAlpha()
                        Text("https://••••••••.•••\n/mcp/••••…••••", style = mono.copy(color = HandsColors.textPrimary.copy(alpha = a * 0.7f)), maxLines = 2)
                    }
                    is Ticket.Failed -> Text(v.reason, style = HandsType.caption.copy(color = HandsColors.textSecondary, textAlign = TextAlign.Center, textDirection = TextDirection.Ltr), maxLines = 3, overflow = TextOverflow.Ellipsis)
                    Ticket.NoWifi -> Text("—", style = mono.copy(color = HandsColors.textTertiary))
                }
            }
        }
        // footer
        AnimatedContent(
            if (done) 3 else when (t) { is Ticket.Ready -> 0; Ticket.Connecting -> 1; is Ticket.Failed -> 2; Ticket.NoWifi -> 4 },
            transitionSpec = { (fadeIn(tween(180)) + scaleIn(spring(0.7f, 500f), 0.92f)) togetherWith fadeOut(tween(100)) },
            label = "ticketFooter",
        ) { k ->
            val (icon, text, color) = when (k) {
                3 -> Triple(HandsIcons.Check, R.string.ticket_copied, HandsColors.success)
                1 -> Triple(null, R.string.ticket_preparing, HandsColors.textSecondary)
                2 -> Triple(HandsIcons.Refresh, R.string.ticket_failed, HandsColors.warning)
                4 -> Triple(HandsIcons.Wifi, R.string.link_no_wifi, HandsColors.warning)
                else -> Triple(HandsIcons.Copy, R.string.ticket_copy, HandsColors.textPrimary)
            }
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                if (icon != null) Icon(icon, null, tint = color, modifier = Modifier.size(18.dp))
                Text(stringResource(text), style = HandsType.label.copy(color = color, fontSize = 15.sp), maxLines = 1)
            }
        }
    }
}

/** One quiet line: pulsing dot + the latest action; new actions slide in vertically. Tap opens the log sheet. */
@Composable
private fun Ticker(state: UiState, onLog: () -> Unit, modifier: Modifier) {
    val latest = state.events.firstOrNull()
    Row(
        modifier
            .height(52.dp)
            .clip(HandsShapes.pill)
            .background(HandsColors.surface)
            .border(1.dp, HandsColors.stroke, HandsShapes.pill)
            .pressable(onClick = onLog)
            .padding(horizontal = 18.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        StatusDot(color = if (state.paused) HandsColors.warning else HandsColors.success, pulse = latest != null && !state.paused)
        AnimatedContent(
            latest?.id,
            modifier = Modifier.weight(1f),
            transitionSpec = { (slideInVertically(spring(0.85f, 380f)) { it } + fadeIn(tween(160))) togetherWith (slideOutVertically(tween(180)) { -it } + fadeOut(tween(120))) },
            label = "ticker",
        ) { id ->
            val e = state.events.firstOrNull { it.id == id }
            if (state.paused) {
                Text(stringResource(R.string.ticker_paused), style = HandsType.label.copy(color = HandsColors.warning, fontSize = 14.sp), maxLines = 1, overflow = TextOverflow.Ellipsis)
            } else if (e == null) {
                val a = shimmerAlpha()
                Text(stringResource(R.string.live_empty), style = HandsType.label.copy(color = HandsColors.textSecondary.copy(alpha = 0.55f + 0.45f * a), fontSize = 14.sp), maxLines = 1, overflow = TextOverflow.Ellipsis)
            } else Row(verticalAlignment = Alignment.CenterVertically) {
                Text(e.tool, style = HandsType.body.copy(fontWeight = FontWeight.Medium, fontSize = 15.sp), maxLines = 1, overflow = TextOverflow.Ellipsis, modifier = Modifier.weight(1f, fill = false))
                val ctx = androidx.compose.ui.platform.LocalContext.current
                val now by rememberNowMs()
                Text("  ·  " + app.hands.ui.Formatters.ago(ctx, now - e.atMs), style = HandsType.label.copy(fontSize = 14.sp), maxLines = 1, softWrap = false)
            }
        }
        val rtl = androidx.compose.ui.platform.LocalLayoutDirection.current == androidx.compose.ui.unit.LayoutDirection.Rtl
        Icon(HandsIcons.ChevronRight, null, tint = HandsColors.textTertiary, modifier = Modifier.size(18.dp).graphicsLayer { scaleX = if (rtl) -1f else 1f })
    }
}
