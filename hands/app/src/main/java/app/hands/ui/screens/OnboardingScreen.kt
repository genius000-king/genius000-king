package app.hands.ui.screens

import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.scaleIn
import androidx.compose.animation.scaleOut
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.lerp
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import app.hands.R
import app.hands.ui.PermKind
import app.hands.ui.UiActions
import app.hands.ui.UiState
import app.hands.ui.components.AnimatedCheck
import app.hands.ui.components.AppMark
import app.hands.ui.components.HandsIcons
import app.hands.ui.components.PrimaryPill
import app.hands.ui.components.enter
import app.hands.ui.components.pressable
import app.hands.ui.theme.HandsColors
import app.hands.ui.theme.HandsShapes
import app.hands.ui.theme.HandsType
import app.hands.ui.theme.LocalMotionEnabled

private enum class Tag(val res: Int) { Required(R.string.tag_required), Recommended(R.string.tag_recommended), Optional(R.string.tag_optional) }

@Composable
fun OnboardingScreen(state: UiState, actions: UiActions, modifier: Modifier = Modifier) {
    Column(modifier.fillMaxSize().statusBarsPadding().navigationBarsPadding()) {
        Column(
            Modifier.weight(1f).verticalScroll(rememberScrollState()).padding(horizontal = 20.dp).padding(top = 24.dp, bottom = 12.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp),
        ) {
            Column(Modifier.enter(0), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                AppMark(56.dp)
                Text(stringResource(R.string.onb_title), style = HandsType.display)
                Text(stringResource(R.string.onb_sub), style = HandsType.body.copy(color = HandsColors.textSecondary))
            }
            PermCard(HandsIcons.Accessibility, R.string.perm_a11y_title, R.string.perm_a11y_why, Tag.Required, state.perms.accessibility, { actions.grant(PermKind.Accessibility) }, Modifier.enter(1))
            PermCard(HandsIcons.Bell, R.string.perm_notif_title, R.string.perm_notif_why, Tag.Recommended, state.perms.notifications, { actions.grant(PermKind.Notifications) }, Modifier.enter(2))
            PermCard(HandsIcons.Battery, R.string.perm_batt_title, R.string.perm_batt_why, Tag.Recommended, state.perms.battery, { actions.grant(PermKind.Battery) }, Modifier.enter(3))
            PermCard(HandsIcons.Folder, R.string.perm_files_title, R.string.perm_files_why, Tag.Optional, state.perms.files, { actions.grant(PermKind.Files) }, Modifier.enter(4))
            Text(stringResource(R.string.onb_privacy), style = HandsType.caption.copy(color = HandsColors.textTertiary), modifier = Modifier.enter(5).padding(horizontal = 6.dp, vertical = 4.dp))
        }
        Box(Modifier.padding(horizontal = 20.dp, vertical = 14.dp).enter(6)) {
            PrimaryPill(stringResource(R.string.onb_continue), actions::finishOnboarding, enabled = state.perms.accessibility)
        }
    }
}


@Composable
private fun PermCard(icon: ImageVector, title: Int, why: Int, tag: Tag, granted: Boolean, onGrant: () -> Unit, modifier: Modifier) {
    val motion = LocalMotionEnabled.current
    val glow = remember { Animatable(0f) }
    var first = remember { booleanArrayOf(true) }
    LaunchedEffect(granted) {
        if (first[0]) { first[0] = false; return@LaunchedEffect }
        if (granted) { glow.snapTo(1f); glow.animateTo(0f, tween(if (motion) 1400 else 0)) }
    }
    val border = lerp(HandsColors.stroke, HandsColors.success.copy(alpha = 0.7f), glow.value)
    Row(
        modifier
            .fillMaxWidth()
            .clip(HandsShapes.card)
            .background(lerp(HandsColors.surface, androidx.compose.ui.graphics.Color(0xFF18221C), glow.value * 0.7f))
            .border(1.dp, border, HandsShapes.card)
            .padding(18.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(14.dp),
    ) {
        Box(Modifier.size(48.dp).clip(CircleShape).background(HandsColors.surfaceRaised).border(1.dp, HandsColors.stroke, CircleShape), contentAlignment = Alignment.Center) {
            Icon(icon, null, tint = HandsColors.textPrimary, modifier = Modifier.size(22.dp))
        }
        Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Text(stringResource(title), style = HandsType.body.copy(fontWeight = FontWeight.SemiBold), maxLines = 1)
            }
            Text(stringResource(tag.res), style = HandsType.caption.copy(color = if (tag == Tag.Required) HandsColors.warning else HandsColors.textTertiary))
            Text(stringResource(why), style = HandsType.caption)
        }
        AnimatedContent(
            granted,
            transitionSpec = { (fadeIn(tween(180)) + scaleIn(initialScale = 0.6f)) togetherWith (fadeOut(tween(120)) + scaleOut(targetScale = 0.6f)) },
            label = "grantMorph",
        ) { g ->
            if (g) AnimatedCheck(true, 44.dp)
            else Box(
                Modifier.clip(HandsShapes.pill).background(HandsColors.pill).pressable(haptic = true, onClick = onGrant).padding(horizontal = 20.dp, vertical = 11.dp),
            ) { Text(stringResource(R.string.grant), style = HandsType.label.copy(color = HandsColors.onPill, fontWeight = FontWeight.SemiBold)) }
        }
    }
}
