package app.hands.ui.screens

import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.animateContentSize
import androidx.compose.animation.core.spring
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.scaleIn
import androidx.compose.animation.scaleOut
import androidx.compose.animation.slideInVertically
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.verticalScroll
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
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextDirection
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import app.hands.R
import app.hands.core.Links
import app.hands.mcp.ServerState
import app.hands.tunnel.TunnelState
import app.hands.ui.SheetKind
import app.hands.ui.UiActions
import app.hands.ui.UiState
import app.hands.ui.components.AppMark
import app.hands.ui.components.CircleIconButton
import app.hands.ui.components.GlassCard
import app.hands.ui.components.HandsIcons
import app.hands.ui.components.HandsToggle
import app.hands.ui.components.PowerOrb
import app.hands.ui.components.StatusDot
import app.hands.ui.components.enter
import app.hands.ui.components.pressable
import app.hands.ui.components.shimmerAlpha
import app.hands.ui.theme.HandsColors
import app.hands.ui.theme.HandsShapes
import app.hands.ui.theme.HandsType
import app.hands.ui.theme.LocalMotionEnabled
import kotlinx.coroutines.delay

/** The single main screen: header, power orb, status line, link card, live feed. */
@Composable
fun MainScreen(state: UiState, actions: UiActions, onSheet: (SheetKind) -> Unit, modifier: Modifier = Modifier) {
    Column(
        modifier
            .fillMaxWidth()
            .verticalScroll(rememberScrollState())
            .padding(horizontal = 20.dp)
            .padding(top = 6.dp, bottom = 24.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(14.dp),
    ) {
        Header({ onSheet(SheetKind.Settings) }, Modifier.enter(0))
        PowerOrb(
            on = state.running, busy = state.starting,
            onToggle = { actions.toggleServer(!(state.running || state.starting)) },
            contentDescription = stringResource(if (state.running) R.string.orb_cd_on else R.string.orb_cd_off),
            modifier = Modifier.enter(1),
        )
        StatusLine(state, Modifier.enter(2))
        LinkCard(state, actions, onSheet, Modifier.enter(3))
        LiveSection(state, onSheet, Modifier.enter(4))
    }
}

@Composable
private fun Header(onSettings: () -> Unit, modifier: Modifier = Modifier) {
    Row(modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.SpaceBetween) {
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            AppMark(42.dp)
            Text(stringResource(R.string.app_name), style = HandsType.headline.copy(fontSize = 22.sp), maxLines = 1)
        }
        CircleIconButton(HandsIcons.Sliders, stringResource(R.string.menu_cd), onSettings, size = 46.dp)
    }
}

@Composable
private fun StatusLine(state: UiState, modifier: Modifier = Modifier) {
    val key = when {
        state.server is ServerState.Error -> 3
        state.starting -> 2
        state.running -> 1
        else -> 0
    }
    AnimatedContent(
        key, modifier = modifier.height(30.dp),
        transitionSpec = { (fadeIn(tween(220)) + slideInVertically(spring(0.85f, 380f)) { it / 3 }) togetherWith fadeOut(tween(120)) },
        label = "statusLabel",
    ) { k ->
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
            if (k == 1) StatusDot()
            Text(
                if (k == 3) stringResource(R.string.orb_error) else stringResource(when (k) { 1 -> R.string.orb_on; 2 -> R.string.orb_starting; else -> R.string.orb_off }),
                style = HandsType.body.copy(
                    fontWeight = FontWeight.Medium, fontSize = 17.sp,
                    color = when (k) { 3 -> HandsColors.danger; 0 -> HandsColors.textSecondary; else -> HandsColors.textPrimary },
                ),
                maxLines = 1,
            )
        }
    }
}

private sealed interface UrlView {
    data class Ready(val url: String, val active: Boolean) : UrlView
    data object Connecting : UrlView
    data object Failed : UrlView
    data object NoWifi : UrlView
    data object NeedsOn : UrlView
}

private fun urlView(state: UiState): UrlView {
    if (state.settings.remoteEnabled) {
        if (!state.running) return UrlView.NeedsOn
        return when (state.tunnel) {
            is TunnelState.Connected -> state.remoteUrl?.let { UrlView.Ready(it, true) } ?: UrlView.Connecting
            is TunnelState.Failed -> UrlView.Failed
            else -> UrlView.Connecting
        }
    }
    return state.localUrl?.let { UrlView.Ready(it, state.running) } ?: UrlView.NoWifi
}

@Composable
private fun LinkCard(state: UiState, actions: UiActions, onSheet: (SheetKind) -> Unit, modifier: Modifier = Modifier) {
    val view = urlView(state)
    var revealed by remember { mutableStateOf(false) }
    GlassCard(modifier.fillMaxWidth().animateContentSize(spring(0.85f, 380f))) {
        UrlBox(view, revealed, { revealed = !revealed }, actions)
        val copyUrl = (view as? UrlView.Ready)?.takeIf { it.active }?.url
        Box(Modifier.padding(top = 12.dp)) { CopyPill(copyUrl) { actions.copy(it) } }
        Row(Modifier.padding(top = 10.dp).fillMaxWidth(), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            Text(stringResource(R.string.link_anywhere), style = HandsType.body.copy(fontSize = 15.sp), modifier = Modifier.weight(1f), maxLines = 1)
            HandsToggle(state.settings.remoteEnabled, { actions.setRemote(it) }, label = stringResource(R.string.link_anywhere))
        }
        Box(Modifier.align(Alignment.CenterHorizontally).padding(top = 2.dp).clip(HandsShapes.pill).pressable { onSheet(SheetKind.Connect) }.padding(horizontal = 14.dp, vertical = 8.dp)) {
            Text(stringResource(R.string.link_how), style = HandsType.label.copy(color = HandsColors.textSecondary, fontSize = 13.sp))
        }
    }
}

@Composable
private fun UrlBox(view: UrlView, revealed: Boolean, onToggle: () -> Unit, actions: UiActions) {
    Row(
        Modifier
            .fillMaxWidth()
            .clip(HandsShapes.inner)
            .background(HandsColors.surfaceRaised)
            .border(1.dp, HandsColors.stroke, HandsShapes.inner)
            .padding(start = 14.dp, end = 4.dp, top = 4.dp, bottom = 4.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        val ltr = HandsType.mono.copy(fontSize = 12.sp, lineHeight = 17.sp, textDirection = TextDirection.Ltr)
        AnimatedContent(
            view, modifier = Modifier.weight(1f),
            transitionSpec = { fadeIn(tween(200)) togetherWith fadeOut(tween(120)) },
            label = "urlState",
        ) { v ->
            when (v) {
                is UrlView.Ready -> Text(
                    if (revealed) v.url else Links.display(v.url),
                    style = ltr.copy(color = if (v.active) HandsColors.textPrimary else HandsColors.textTertiary),
                    maxLines = if (revealed) 3 else 2, overflow = TextOverflow.Ellipsis,
                )
                UrlView.Connecting -> {
                    val a = shimmerAlpha()
                    Text(stringResource(R.string.link_connecting), style = HandsType.label.copy(color = HandsColors.textPrimary.copy(alpha = a)))
                }
                UrlView.Failed -> Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    Text(stringResource(R.string.link_failed), style = HandsType.label.copy(color = HandsColors.danger))
                    Box(Modifier.clip(HandsShapes.pill).pressable { actions.retryTunnel() }.padding(horizontal = 8.dp, vertical = 4.dp)) {
                        Text(stringResource(R.string.link_retry), style = HandsType.label.copy(color = HandsColors.textPrimary))
                    }
                }
                UrlView.NoWifi -> Text(stringResource(R.string.link_no_wifi), style = HandsType.label.copy(color = HandsColors.warning))
                UrlView.NeedsOn -> Text(stringResource(R.string.link_needs_on), style = HandsType.label.copy(color = HandsColors.textTertiary))
            }
        }
        if (view is UrlView.Ready) {
            Box(
                Modifier.size(40.dp).clip(CircleShape).pressable(onClick = onToggle),
                contentAlignment = Alignment.Center,
            ) {
                AnimatedContent(revealed, transitionSpec = { (fadeIn(tween(140)) + scaleIn(initialScale = 0.6f)) togetherWith (fadeOut(tween(100)) + scaleOut(targetScale = 0.6f)) }, label = "eye") { r ->
                    Icon(if (r) HandsIcons.EyeOff else HandsIcons.Eye, stringResource(if (r) R.string.link_hide else R.string.link_show), tint = HandsColors.textSecondary, modifier = Modifier.size(19.dp))
                }
            }
        }
    }
}

/** Full-width pill: "Copy link" morphs into a green "Copied" for 1.5 s. Copies the FULL url. */
@Composable
private fun CopyPill(url: String?, onCopy: (String) -> Unit) {
    var done by remember { mutableStateOf(false) }
    LaunchedEffect(done) { if (done) { delay(1500); done = false } }
    val enabled = url != null
    val bg by animateColorAsState(
        when { done -> Color0Green; enabled -> HandsColors.pill; else -> HandsColors.pill.copy(alpha = 0.16f) },
        spring(0.82f, 380f), label = "copyBg",
    )
    val fg by animateColorAsState(
        when { done -> HandsColors.success; enabled -> HandsColors.onPill; else -> HandsColors.textTertiary },
        spring(0.82f, 380f), label = "copyFg",
    )
    Row(
        Modifier
            .fillMaxWidth()
            .height(54.dp)
            .clip(HandsShapes.pill)
            .background(bg)
            .pressable(enabled = enabled, haptic = true) { if (url != null) { onCopy(url); done = true } },
        horizontalArrangement = Arrangement.Center,
        verticalAlignment = Alignment.CenterVertically,
    ) {
        AnimatedContent(
            done,
            transitionSpec = { (fadeIn(tween(160)) + scaleIn(spring(0.7f, 500f), 0.85f)) togetherWith (fadeOut(tween(100)) + scaleOut(targetScale = 0.85f)) },
            label = "copyLabel",
        ) { d ->
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Icon(if (d) HandsIcons.Check else HandsIcons.Copy, null, tint = fg, modifier = Modifier.size(19.dp))
                Text(stringResource(if (d) R.string.link_copied else R.string.link_copy), style = HandsType.body.copy(fontWeight = FontWeight.SemiBold, color = fg))
            }
        }
    }
}

private val Color0Green = androidx.compose.ui.graphics.Color(0xFF1B2D23)

@Composable
private fun LiveSection(state: UiState, onSheet: (SheetKind) -> Unit, modifier: Modifier = Modifier) {
    Column(modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Row(Modifier.fillMaxWidth().padding(horizontal = 6.dp), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.SpaceBetween) {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                Text(stringResource(R.string.live_title), style = HandsType.label.copy(fontSize = 14.sp))
            }
            Box(Modifier.clip(HandsShapes.pill).pressable { onSheet(SheetKind.Log) }.padding(horizontal = 10.dp, vertical = 6.dp)) {
                Text(stringResource(R.string.live_all), style = HandsType.label.copy(color = HandsColors.textPrimary, fontSize = 14.sp))
            }
        }
        if (state.events.isEmpty()) {
            val a = shimmerAlpha()
            Row(
                Modifier.fillMaxWidth().padding(vertical = 14.dp),
                horizontalArrangement = Arrangement.Center, verticalAlignment = Alignment.CenterVertically,
            ) {
                Box(Modifier.size(6.dp).background(HandsColors.textTertiary.copy(alpha = a), CircleShape))
                Box(Modifier.size(8.dp))
                Text(stringResource(R.string.live_empty), style = HandsType.caption.copy(color = HandsColors.textSecondary.copy(alpha = 0.6f + 0.4f * a)), textAlign = TextAlign.Center)
            }
        } else {
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                state.events.take(3).forEach { e -> androidx.compose.runtime.key(e.id) { EventRow(e, compact = true) } }
            }
        }
    }
}
