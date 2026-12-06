package app.hands.ui.screens

import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.animateContentSize
import androidx.compose.animation.core.animateIntAsState
import androidx.compose.animation.core.spring
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.slideInHorizontally
import androidx.compose.animation.slideOutHorizontally
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp
import app.hands.R
import app.hands.mcp.ServerState
import app.hands.tunnel.TunnelProviders
import app.hands.tunnel.TunnelState
import app.hands.ui.Formatters
import app.hands.ui.SheetKind
import app.hands.ui.UiActions
import app.hands.ui.UiState
import app.hands.ui.components.CopyButton
import app.hands.ui.components.CircleIconButton
import app.hands.ui.components.GlassCard
import app.hands.ui.components.HandsIcons
import app.hands.ui.components.HandsToggle
import app.hands.ui.components.OutlinePill
import app.hands.ui.components.PillSegmented
import app.hands.ui.components.PowerOrb
import app.hands.ui.components.StatTile
import app.hands.ui.components.StatusDot
import app.hands.ui.components.enter
import app.hands.ui.components.pressable
import app.hands.ui.components.shimmerAlpha
import app.hands.ui.theme.HandsColors
import app.hands.ui.theme.HandsShapes
import app.hands.ui.theme.HandsType
import app.hands.ui.theme.LocalMotionEnabled

@Composable
fun HomeScreen(state: UiState, actions: UiActions, onSheet: (SheetKind) -> Unit, modifier: Modifier = Modifier, initialConnTab: Int = 0) {
    var tab by rememberSaveable { mutableIntStateOf(initialConnTab) }
    Column(
        modifier
            .fillMaxWidth()
            .verticalScroll(rememberScrollState())
            .padding(horizontal = 20.dp)
            .padding(top = 8.dp, bottom = 28.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(14.dp),
    ) {
        PowerOrb(
            on = state.running, busy = state.starting,
            onToggle = { actions.toggleServer(!(state.running || state.starting)) },
            contentDescription = stringResource(if (state.running) R.string.orb_on else R.string.orb_off),
            modifier = Modifier.enter(0),
        )
        StatusLabel(state, Modifier.enter(1))
        ConnectionCard(state, actions, tab, { tab = it }, onSheet, Modifier.enter(2))
        StatsGrid(state, Modifier.enter(3))
        Box(
            Modifier
                .clip(HandsShapes.pill)
                .pressable { onSheet(SheetKind.Connect) }
                .padding(horizontal = 18.dp, vertical = 10.dp)
                .enter(5),
        ) {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Icon(HandsIcons.Link, null, tint = HandsColors.textSecondary, modifier = Modifier.size(18.dp))
                Text(stringResource(R.string.how_to_connect), style = HandsType.label.copy(color = HandsColors.textPrimary))
            }
        }
    }
}

@Composable
private fun StatusLabel(state: UiState, modifier: Modifier = Modifier) {
    val key = when {
        state.server is ServerState.Error -> 3
        state.starting -> 2
        state.running -> 1
        else -> 0
    }
    AnimatedContent(
        key,
        modifier = modifier,
        transitionSpec = { (fadeIn(tween(220)) + slideInHorizontally(spring(0.85f, 380f)) { it / 8 }) togetherWith fadeOut(tween(120)) },
        label = "statusLabel",
    ) { k ->
        Column(horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(2.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                if (k == 1) StatusDot()
                Text(
                    stringResource(when (k) { 1 -> R.string.orb_on; 2 -> R.string.orb_starting; 3 -> R.string.orb_error; else -> R.string.orb_off }),
                    style = HandsType.title.copy(color = if (k == 3) HandsColors.danger else HandsColors.textPrimary),
                )
            }
            Text(
                if (k == 3) (state.server as? ServerState.Error)?.message.orEmpty() else stringResource(if (k == 1) R.string.orb_hint_on else R.string.orb_hint_off),
                style = HandsType.caption, textAlign = TextAlign.Center, modifier = Modifier.padding(horizontal = 16.dp),
            )
        }
    }
}

@Composable
private fun ConnectionCard(state: UiState, actions: UiActions, tab: Int, onTab: (Int) -> Unit, onSheet: (SheetKind) -> Unit, modifier: Modifier = Modifier) {
    val rtl = LocalLayoutDirection.current == LayoutDirection.Rtl
    GlassCard(modifier.fillMaxWidth().animateContentSize(spring(0.85f, 380f))) {
        PillSegmented(
            listOf(stringResource(R.string.conn_local), stringResource(R.string.conn_remote)), tab, onTab,
            modifier = Modifier.fillMaxWidth(), fill = true,
        )
        Box(Modifier.padding(top = 16.dp)) {
            AnimatedContent(
                tab,
                transitionSpec = {
                    val dir = (if (targetState > initialState) 1 else -1) * (if (rtl) -1 else 1)
                    (slideInHorizontally(spring(0.85f, 380f)) { dir * it / 4 } + fadeIn(tween(200))) togetherWith
                        (slideOutHorizontally(tween(180)) { -dir * it / 4 } + fadeOut(tween(120)))
                },
                label = "connTab",
            ) { t -> if (t == 0) LocalPane(state, actions, onSheet) else RemotePane(state, actions, onSheet) }
        }
    }
}

@Composable
private fun LocalPane(state: UiState, actions: UiActions, onSheet: (SheetKind) -> Unit) {
    Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
        if (state.localUrl == null) {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                Icon(HandsIcons.Wifi, null, tint = HandsColors.warning, modifier = Modifier.size(22.dp))
                Column {
                    Text(stringResource(R.string.conn_not_wifi), style = HandsType.body.copy(color = HandsColors.warning, fontWeight = androidx.compose.ui.text.font.FontWeight.SemiBold))
                    Text(stringResource(R.string.conn_not_wifi_hint), style = HandsType.caption)
                }
            }
        } else {
            Text(stringResource(R.string.conn_local_label), style = HandsType.label)
            UrlRow(state.localUrl, dim = !state.running, actions = actions, onQr = { onSheet(SheetKind.Qr) })
            if (!state.running) Text(stringResource(R.string.conn_starts_hint), style = HandsType.caption.copy(color = HandsColors.textTertiary))
        }
    }
}

@Composable
private fun RemotePane(state: UiState, actions: UiActions, onSheet: (SheetKind) -> Unit) {
    val on = state.settings.remoteEnabled
    Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            Column(Modifier.weight(1f)) {
                Text(stringResource(R.string.remote_title), style = HandsType.body.copy(fontWeight = androidx.compose.ui.text.font.FontWeight.SemiBold))
                Text(stringResource(R.string.remote_sub), style = HandsType.caption)
            }
            HandsToggle(on, { actions.setRemote(it) }, label = stringResource(R.string.remote_title))
        }
        if (on) {
            AnimatedContent(
                if (!state.running) 9 else when (state.tunnel) { is TunnelState.Connected -> 1; is TunnelState.Failed -> 2; else -> 0 },
                transitionSpec = { fadeIn(tween(220)) togetherWith fadeOut(tween(120)) },
                label = "tunnelState",
            ) { k ->
                Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    when (k) {
                        9 -> Text(stringResource(R.string.remote_needs_on), style = HandsType.caption.copy(color = HandsColors.warning))
                        0 -> {
                            val a = shimmerAlpha()
                            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                Box(Modifier.size(8.dp).background(HandsColors.warning.copy(alpha = a), androidx.compose.foundation.shape.CircleShape))
                                Text(stringResource(R.string.remote_connecting), style = HandsType.label.copy(color = HandsColors.textPrimary.copy(alpha = a)))
                            }
                        }
                        1 -> {
                            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                                StatusDot()
                                Text(stringResource(R.string.remote_connected), style = HandsType.label.copy(color = HandsColors.textPrimary))
                            }
                            state.remoteUrl?.let { UrlRow(it, dim = false, actions = actions, onQr = { onSheet(SheetKind.Qr) }) }
                        }
                        else -> {
                            val f = state.tunnel as? TunnelState.Failed
                            Text(stringResource(R.string.remote_failed, f?.message.orEmpty().take(80)), style = HandsType.caption.copy(color = HandsColors.danger))
                            if (f != null) Text(stringResource(R.string.remote_retry_in, (f.retryInMs / 1000).toInt()), style = HandsType.caption.copy(color = HandsColors.textTertiary))
                            OutlinePill(stringResource(R.string.remote_retry), { actions.retryTunnel() }, Modifier.heightIn(max = 44.dp))
                        }
                    }
                }
            }
            Text(
                stringResource(R.string.remote_note, TunnelProviders.byId(state.settings.tunnelProvider).displayName),
                style = HandsType.caption.copy(color = HandsColors.textTertiary),
            )
        } else {
            Text(stringResource(R.string.remote_off_hint), style = HandsType.caption.copy(color = HandsColors.textTertiary))
        }
    }
}

@Composable
fun UrlRow(url: String, dim: Boolean, actions: UiActions, onQr: () -> Unit) {
    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        Box(
            Modifier
                .weight(1f)
                .clip(HandsShapes.inner)
                .background(HandsColors.surfaceRaised)
                .border(1.dp, HandsColors.stroke, HandsShapes.inner)
                .padding(horizontal = 14.dp, vertical = 12.dp),
        ) {
            Text(
                url,
                style = HandsType.mono.copy(color = if (dim) HandsColors.textSecondary else HandsColors.textPrimary, textDirection = androidx.compose.ui.text.style.TextDirection.Ltr),
                maxLines = 4,
                modifier = Modifier.fillMaxWidth(),
            )
        }
        Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
            CopyButton({ actions.copy(url) }, stringResource(R.string.conn_copy))
            CircleIconButton(HandsIcons.Qr, stringResource(R.string.conn_qr), onQr, size = 44.dp)
        }
    }
}

@Composable
private fun StatsGrid(state: UiState, modifier: Modifier = Modifier) {
    val actionsN by animateIntAsState(state.actionCount, spring(0.85f, 300f), label = "nActions")
    val clientsN by animateIntAsState(state.clients, spring(0.85f, 300f), label = "nClients")
    val last = state.events.firstOrNull()?.tool
    Column(modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(14.dp)) {
        Row(horizontalArrangement = Arrangement.spacedBy(14.dp)) {
            StatTile(stringResource(R.string.stat_actions), "$actionsN", Modifier.weight(1f))
            StatTile(stringResource(R.string.stat_clients), "$clientsN", Modifier.weight(1f))
        }
        Row(horizontalArrangement = Arrangement.spacedBy(14.dp)) {
            LastActionTile(last, Modifier.weight(1f))
            UptimeTile(state, Modifier.weight(1f))
        }
    }
}

@Composable
private fun LastActionTile(last: String?, modifier: Modifier) {
    Column(
        modifier
            .clip(HandsShapes.card)
            .background(HandsColors.surface, HandsShapes.card)
            .border(1.dp, HandsColors.stroke, HandsShapes.card)
            .padding(horizontal = 20.dp, vertical = 18.dp),
        verticalArrangement = Arrangement.spacedBy(6.dp),
    ) {
        Text(stringResource(R.string.stat_last), style = HandsType.label, maxLines = 1)
        AnimatedContent(last ?: "—", transitionSpec = { (fadeIn(tween(200)) + slideInHorizontally { it / 6 }) togetherWith fadeOut(tween(100)) }, label = "lastTool") { t ->
            Text(t, style = HandsType.headline.copy(fontSize = androidx.compose.ui.unit.TextUnit(20f, androidx.compose.ui.unit.TextUnitType.Sp)), maxLines = 1, overflow = androidx.compose.ui.text.style.TextOverflow.Ellipsis)
        }
    }
}

@Composable
private fun UptimeTile(state: UiState, modifier: Modifier) {
    val st = state.server as? ServerState.Running
    val value = if (st == null) "—" else {
        val now by rememberNowMs()
        Formatters.uptime(now - st.startedAtMs)
    }
    StatTile(stringResource(R.string.stat_uptime), value, modifier)
}
