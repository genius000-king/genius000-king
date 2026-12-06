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
import app.hands.ui.theme.HandsColors
import app.hands.ui.theme.HandsShapes
import app.hands.ui.theme.HandsType

/** Best link to hand out: the public URL when the tunnel is up, otherwise the LAN URL. */
fun UiState.bestUrl(): String? = remoteUrl ?: localUrl

@Composable
private fun CodeBox(text: String, actions: UiActions, modifier: Modifier = Modifier) {
    Row(
        modifier
            .fillMaxWidth()
            .clip(HandsShapes.inner)
            .background(HandsColors.surfaceRaised)
            .border(1.dp, HandsColors.stroke, HandsShapes.inner)
            .padding(start = 14.dp, top = 8.dp, bottom = 8.dp, end = 8.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        Text(text, style = HandsType.mono.copy(fontSize = androidx.compose.ui.unit.TextUnit(12.5f, androidx.compose.ui.unit.TextUnitType.Sp), textDirection = TextDirection.Ltr), modifier = Modifier.weight(1f).padding(vertical = 4.dp))
        CopyButton({ actions.copy(text) }, stringResource(R.string.conn_copy), size = 40.dp)
    }
}

@Composable
private fun Snippet(title: String, body: String?, hint: String?, actions: UiActions, index: Int) {
    Column(Modifier.enter(index).fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text(title, style = HandsType.body.copy(fontWeight = FontWeight.SemiBold))
        if (hint != null) Text(hint, style = HandsType.caption)
        if (body != null) CodeBox(body, actions)
    }
}

@Composable
fun ConnectSheetContent(state: UiState, actions: UiActions) {
    val local = state.localUrl
    val remote = state.remoteUrl
    val urls = remember(local, remote) { listOfNotNull(remote?.let { 1 }, local?.let { 0 }) }
    var pick by remember { mutableStateOf(0) }
    val url: String? = when {
        remote != null && local != null -> if (pick == 0) remote else local
        else -> remote ?: local
    }
    Column(verticalArrangement = Arrangement.spacedBy(18.dp)) {
        if (url == null) {
            Text(stringResource(R.string.connect_no_link), style = HandsType.body.copy(color = HandsColors.textSecondary))
        } else {
            if (remote != null && local != null) {
                PillSegmented(listOf(stringResource(R.string.conn_remote), stringResource(R.string.conn_local)), pick, { pick = it }, fill = true, modifier = Modifier.fillMaxWidth())
            }
            Snippet(stringResource(R.string.connect_claude_code), Links.claudeCode(url), null, actions, 0)
            Snippet(stringResource(R.string.connect_json), Links.json(url), null, actions, 1)
            Snippet(
                stringResource(R.string.connect_claude_ai),
                remote,
                stringResource(if (remote != null) R.string.connect_claude_ai_steps else R.string.connect_need_remote),
                actions, 2,
            )
            Column(Modifier.enter(3).fillMaxWidth(), horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(12.dp)) {
                QrCode(url, size = 200.dp)
                Text(stringResource(R.string.qr_title), style = HandsType.caption)
            }
            val base = url.substringBefore("/mcp/")
            val live = Links.live(base, state.settings.token)
            Snippet(stringResource(R.string.connect_watch_live), live, null, actions, 4)
        }
    }
}

@Composable
fun QrSheetContent(state: UiState, actions: UiActions) {
    val url = state.bestUrl()
    Column(Modifier.fillMaxWidth(), horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(16.dp)) {
        if (url == null) Text(stringResource(R.string.connect_no_link), style = HandsType.body.copy(color = HandsColors.textSecondary))
        else {
            QrCode(url, size = 260.dp)
            Text(stringResource(R.string.qr_title), style = HandsType.caption)
            CodeBox(url, actions)
        }
    }
}

// ------------------------------------------------------------------ Settings

@Composable
private fun SettingRow(title: String, sub: String? = null, trailing: @Composable () -> Unit) {
    Row(Modifier.fillMaxWidth().padding(vertical = 6.dp), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
        Column(Modifier.weight(1f)) {
            Text(title, style = HandsType.body.copy(fontWeight = FontWeight.Medium))
            if (sub != null) Text(sub, style = HandsType.caption)
        }
        trailing()
    }
}

@Composable
private fun SettingBlock(title: String, content: @Composable () -> Unit) {
    Column(Modifier.fillMaxWidth().padding(vertical = 6.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Text(title, style = HandsType.body.copy(fontWeight = FontWeight.Medium))
        content()
    }
}

@Composable
fun SettingsSheetContent(state: UiState, actions: UiActions) {
    val s = state.settings
    var confirm by remember { mutableStateOf(false) }
    Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
        SettingRow(stringResource(R.string.set_port), stringResource(R.string.set_port_hint)) { PortField(s.port, actions::setPort) }
        SettingRow(stringResource(R.string.set_indicators), stringResource(R.string.set_indicators_sub)) { HandsToggle(s.touchIndicators, actions::setTouchIndicators) }
        SettingRow(stringResource(R.string.set_keep), stringResource(R.string.set_keep_sub)) { HandsToggle(s.keepRunning, actions::setKeepRunning) }
        SettingBlock(stringResource(R.string.set_provider)) {
            val ids = TunnelProviders.all
            PillSegmented(ids.map { TunnelProviders.byId(it).displayName }, ids.indexOf(s.tunnelProvider).coerceAtLeast(0), { actions.setProvider(ids[it]) }, fill = true, modifier = Modifier.fillMaxWidth())
        }
        SettingBlock(stringResource(R.string.set_quality)) {
            val sizes = listOf(1080, 1600, 2400)
            PillSegmented(sizes.map { "$it" }, sizes.indexOf(s.screenshotMaxSide).coerceAtLeast(0), { actions.setMaxSide(sizes[it]) }, fill = true, modifier = Modifier.fillMaxWidth())
        }
        SettingBlock(stringResource(R.string.set_language)) {
            val langs = listOf("system", "ar", "en")
            PillSegmented(listOf(stringResource(R.string.lang_system), "العربية", "English"), langs.indexOf(s.language).coerceAtLeast(0), { actions.setLanguage(langs[it]) }, fill = true, modifier = Modifier.fillMaxWidth())
        }
        SettingBlock(stringResource(R.string.set_token)) {
            AnimatedContent(confirm, transitionSpec = { fadeIn(tween(200)) togetherWith fadeOut(tween(120)) }, label = "regen") { c ->
                if (!c) OutlinePill(stringResource(R.string.set_token_regen), { confirm = true }, Modifier.fillMaxWidth(), tint = HandsColors.danger)
                else Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    Text(stringResource(R.string.set_token_confirm), style = HandsType.caption.copy(color = HandsColors.warning))
                    Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                        OutlinePill(stringResource(R.string.cancel), { confirm = false }, Modifier.weight(1f))
                        OutlinePill(stringResource(R.string.confirm_regen), { confirm = false; actions.regenerateToken() }, Modifier.weight(1f), tint = HandsColors.danger)
                    }
                }
            }
        }
        OutlinePill(stringResource(R.string.set_setup), actions::reopenOnboarding, Modifier.fillMaxWidth().padding(top = 6.dp))
        Text(stringResource(R.string.about_text, state.version), style = HandsType.caption.copy(color = HandsColors.textTertiary), modifier = Modifier.padding(top = 10.dp), textAlign = TextAlign.Start)
    }
}

@Composable
private fun PortField(port: Int, onCommit: (Int) -> Unit) {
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
