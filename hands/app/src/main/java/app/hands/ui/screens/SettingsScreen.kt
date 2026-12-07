package app.hands.ui.screens

import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.core.spring
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.scaleIn
import androidx.compose.animation.scaleOut
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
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
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import app.hands.R
import app.hands.tunnel.TunnelProviders
import app.hands.ui.PermKind
import app.hands.ui.UiActions
import app.hands.ui.UiState
import app.hands.ui.components.CircleIconButton
import app.hands.ui.components.Collapsible
import app.hands.ui.components.HandsIcons
import app.hands.ui.components.HandsToggle
import app.hands.ui.components.OutlinePill
import app.hands.ui.components.PillSegmented
import app.hands.ui.components.enter
import app.hands.ui.components.pressable
import app.hands.ui.theme.HandsColors
import app.hands.ui.theme.HandsShapes
import app.hands.ui.theme.HandsType

/** Full-screen settings: grouped glass cards, each row = icon circle + title + trailing control or chevron. */
@Composable
fun SettingsScreen(
    state: UiState,
    actions: UiActions,
    onBack: () -> Unit,
    onConnect: () -> Unit,
    onLog: () -> Unit,
    modifier: Modifier = Modifier,
    initialAdvancedOpen: Boolean = false,
) {
    val s = state.settings
    var confirm by remember { mutableStateOf(false) }
    val backRtl = LocalLayoutDirection.current == LayoutDirection.Rtl
    Box(modifier.fillMaxSize()) {
        Column(Modifier.fillMaxSize()) {
            Row(Modifier.fillMaxWidth().padding(horizontal = 20.dp, vertical = 8.dp), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(14.dp)) {
                CircleIconButton(HandsIcons.Back, stringResource(R.string.back_cd), onBack, size = 46.dp, modifier = Modifier.graphicsLayer { scaleX = if (backRtl) -1f else 1f })
                Text(stringResource(R.string.settings_title), style = HandsType.title, maxLines = 1)
            }
            Column(
                Modifier.weight(1f).verticalScroll(rememberScrollState(if (initialAdvancedOpen) 100000 else 0)).padding(horizontal = 20.dp).padding(top = 8.dp, bottom = 28.dp),
                verticalArrangement = Arrangement.spacedBy(22.dp),
            ) {
                Section(R.string.sec_link, Modifier.enter(0)) {
                    Row1(HandsIcons.Link, stringResource(R.string.row_connect), onConnect) { Chevron() }
                    Divider()
                    Row1(HandsIcons.Key, stringResource(R.string.set_token_regen), { confirm = true }, titleColor = HandsColors.danger) { Chevron() }
                }
                Section(R.string.sec_behavior, Modifier.enter(1)) {
                    Row1(HandsIcons.Tap, stringResource(R.string.set_indicators)) { HandsToggle(s.touchIndicators, actions::setTouchIndicators, label = stringResource(R.string.set_indicators)) }
                    Divider()
                    Row1(HandsIcons.Clock, stringResource(R.string.set_keep)) { HandsToggle(s.keepRunning, actions::setKeepRunning, label = stringResource(R.string.set_keep)) }
                    Divider()
                    Row1(HandsIcons.Keyboard, stringResource(R.string.set_keep_kbd)) { HandsToggle(s.keepHandsKeyboard, actions::setKeepHandsKeyboard, label = stringResource(R.string.set_keep_kbd)) }
                    Divider()
                    Row1(HandsIcons.Clock, stringResource(R.string.set_pace), subtitle = stringResource(R.string.set_pace_sub)) { HandsToggle(s.visiblePace, actions::setVisiblePace, label = stringResource(R.string.set_pace)) }
                    Divider()
                    Row1(HandsIcons.Globe, stringResource(R.string.set_language)) {}
                    val langs = listOf("system", "ar", "en")
                    Box(Modifier.padding(start = 16.dp, end = 16.dp, bottom = 16.dp)) {
                        PillSegmented(listOf(stringResource(R.string.lang_system), "العربية", "English"), langs.indexOf(s.language).coerceAtLeast(0), { actions.setLanguage(langs[it]) }, itemHeight = 36.dp, fill = true, modifier = Modifier.fillMaxWidth())
                    }
                }
                Section(R.string.sec_recording, Modifier.enter(2)) {
                    Row1(HandsIcons.Record, stringResource(R.string.row_sessions), onLog) { Chevron() }
                    Divider()
                    Row1(HandsIcons.Folder, stringResource(R.string.row_folder), actions::openRecordings) { Chevron() }
                }
                Section(R.string.sec_perms, Modifier.enter(3)) {
                    PermRow(HandsIcons.Accessibility, R.string.perm_a11y_title, state.perms.accessibility, true) { actions.grant(PermKind.Accessibility) }
                    Divider()
                    PermRow(HandsIcons.Bell, R.string.perm_notif_title, state.perms.notifications, false) { actions.grant(PermKind.Notifications) }
                    Divider()
                    PermRow(HandsIcons.Battery, R.string.perm_batt_title, state.perms.battery, false) { actions.grant(PermKind.Battery) }
                    Divider()
                    PermRow(HandsIcons.Folder, R.string.perm_files_title, state.perms.files, false) { actions.grant(PermKind.Files) }
                    Divider()
                    PermRow(HandsIcons.Keyboard, R.string.perm_kbd_title, state.perms.keyboard, false) { actions.grant(PermKind.Keyboard) }
                }
                Collapsible(stringResource(R.string.set_advanced), Modifier.enter(4), initiallyOpen = initialAdvancedOpen) {
                    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                        SettingRow(stringResource(R.string.set_port)) { PortField(s.port, actions::setPort) }
                        SettingBlock(stringResource(R.string.set_provider)) {
                            val ids = TunnelProviders.all
                            PillSegmented(ids.map { TunnelProviders.byId(it).displayName }, ids.indexOf(s.tunnelProvider).coerceAtLeast(0), { actions.setProvider(ids[it]) }, fill = true, modifier = Modifier.fillMaxWidth())
                        }
                        SettingBlock(stringResource(R.string.set_quality)) {
                            val sizes = listOf(1080, 1600, 2400)
                            PillSegmented(sizes.map { "$it" }, sizes.indexOf(s.screenshotMaxSide).coerceAtLeast(0), { actions.setMaxSide(sizes[it]) }, fill = true, modifier = Modifier.fillMaxWidth())
                        }
                    }
                }
                Text(
                    stringResource(R.string.settings_footer, stringResource(R.string.app_name), state.version),
                    style = HandsType.caption.copy(color = HandsColors.textTertiary), textAlign = TextAlign.Center,
                    modifier = Modifier.fillMaxWidth().padding(top = 4.dp),
                )
            }
        }
        ConfirmDialog(confirm, stringResource(R.string.set_token_confirm), stringResource(R.string.confirm_regen), { confirm = false }) { confirm = false; actions.regenerateToken() }
    }
}

@Composable
private fun Section(label: Int, modifier: Modifier = Modifier, content: @Composable ColumnScope.() -> Unit) {
    Column(modifier, verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text(stringResource(label), style = HandsType.label.copy(fontSize = 13.sp), modifier = Modifier.padding(horizontal = 8.dp))
        Column(
            Modifier.fillMaxWidth().clip(HandsShapes.card).background(HandsColors.surface).border(1.dp, HandsColors.stroke, HandsShapes.card),
            content = content,
        )
    }
}

@Composable
private fun Divider() = Box(Modifier.fillMaxWidth().padding(horizontal = 16.dp).height(1.dp).background(HandsColors.stroke))

@Composable
private fun Chevron() {
    val rtl = LocalLayoutDirection.current == LayoutDirection.Rtl
    Icon(HandsIcons.ChevronRight, null, tint = HandsColors.textTertiary, modifier = Modifier.size(20.dp).graphicsLayer { scaleX = if (rtl) -1f else 1f })
}

@Composable
private fun Row1(icon: ImageVector, title: String, onClick: (() -> Unit)? = null, titleColor: Color = HandsColors.textPrimary, subtitle: String? = null, trailing: @Composable () -> Unit) {
    Row(
        Modifier
            .fillMaxWidth()
            .let { if (onClick != null) it.pressable(onClick = onClick) else it }
            .padding(horizontal = 16.dp, vertical = 12.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(14.dp),
    ) {
        Box(Modifier.size(40.dp).clip(CircleShape).background(HandsColors.surfaceRaised).border(1.dp, HandsColors.stroke, CircleShape), contentAlignment = Alignment.Center) {
            Icon(icon, null, tint = HandsColors.textPrimary, modifier = Modifier.size(19.dp))
        }
        Column(Modifier.weight(1f)) {
            Text(title, style = HandsType.body.copy(fontSize = 16.sp, fontWeight = FontWeight.Medium, color = titleColor), maxLines = 2)
            if (subtitle != null) Text(subtitle, style = HandsType.body.copy(fontSize = 12.sp, color = HandsColors.textSecondary), maxLines = 3)
        }
        trailing()
    }
}

@Composable
private fun PermRow(icon: ImageVector, title: Int, granted: Boolean, required: Boolean, onClick: () -> Unit) {
    Row1(icon, stringResource(title), if (granted) null else onClick) {
        if (granted) Icon(HandsIcons.Check, null, tint = HandsColors.success, modifier = Modifier.size(22.dp))
        else Box(
            Modifier.clip(HandsShapes.pill).background(if (required) HandsColors.warning.copy(alpha = 0.16f) else HandsColors.surfaceRaised)
                .border(1.dp, if (required) HandsColors.warning.copy(alpha = 0.5f) else HandsColors.strokeStrong, HandsShapes.pill)
                .padding(horizontal = 14.dp, vertical = 6.dp),
        ) {
            Text(stringResource(if (required) R.string.tag_required else R.string.grant), style = HandsType.label.copy(color = if (required) HandsColors.warning else HandsColors.textPrimary, fontSize = 13.sp))
        }
    }
}

/** Glass confirmation dialog over a scrim. */
@Composable
private fun ConfirmDialog(visible: Boolean, text: String, confirmLabel: String, onDismiss: () -> Unit, onConfirm: () -> Unit) {
    AnimatedVisibility(visible, enter = fadeIn(tween(180)), exit = fadeOut(tween(140))) {
        Box(
            Modifier.fillMaxSize().background(Color.Black.copy(alpha = 0.6f)).clickable(interactionSource = remember { MutableInteractionSource() }, indication = null, onClick = onDismiss),
            contentAlignment = Alignment.Center,
        ) {
            AnimatedVisibility(visible, enter = scaleIn(spring(0.8f, 420f), 0.9f) + fadeIn(), exit = scaleOut(targetScale = 0.95f) + fadeOut()) {
                Column(
                    Modifier.padding(32.dp).clip(HandsShapes.card).background(HandsColors.surfaceSolid).border(1.dp, HandsColors.strokeStrong, HandsShapes.card)
                        .clickable(interactionSource = remember { MutableInteractionSource() }, indication = null, onClick = {}).padding(24.dp),
                    verticalArrangement = Arrangement.spacedBy(20.dp),
                ) {
                    Text(text, style = HandsType.body)
                    Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                        OutlinePill(stringResource(R.string.cancel), onDismiss, Modifier.weight(1f))
                        OutlinePill(confirmLabel, onConfirm, Modifier.weight(1f), tint = HandsColors.danger)
                    }
                }
            }
        }
    }
}
