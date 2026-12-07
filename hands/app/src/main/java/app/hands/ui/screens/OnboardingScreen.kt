package app.hands.ui.screens

import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.animateDpAsState
import androidx.compose.animation.core.spring
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.scaleIn
import androidx.compose.animation.scaleOut
import androidx.compose.animation.slideInHorizontally
import androidx.compose.animation.slideOutHorizontally
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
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
import kotlinx.coroutines.delay

private class Step(val kind: PermKind, val icon: ImageVector, val title: Int, val why: Int, val tag: Int?)

private val steps = listOf(
    Step(PermKind.Accessibility, HandsIcons.Accessibility, R.string.perm_a11y_title, R.string.perm_a11y_why, R.string.tag_required),
    Step(PermKind.Notifications, HandsIcons.Bell, R.string.perm_notif_title, R.string.perm_notif_why, null),
    Step(PermKind.Battery, HandsIcons.Battery, R.string.perm_batt_title, R.string.perm_batt_why, null),
    Step(PermKind.Files, HandsIcons.Folder, R.string.perm_files_title, R.string.perm_files_why, R.string.tag_optional),
    Step(PermKind.Keyboard, HandsIcons.Keyboard, R.string.perm_kbd_title, R.string.perm_kbd_why, R.string.tag_optional),
)

private fun UiState.granted(k: PermKind) = when (k) {
    PermKind.Accessibility -> perms.accessibility
    PermKind.Notifications -> perms.notifications
    PermKind.Battery -> perms.battery
    PermKind.Files -> perms.files
    PermKind.Keyboard -> perms.keyboard
}

/** One permission at a time. Auto-advances (with an animation) when granted; ends on a check and lands on the main screen. */
@Composable
fun OnboardingScreen(state: UiState, actions: UiActions, modifier: Modifier = Modifier, initialStep: Int = -1) {
    val rtl = LocalLayoutDirection.current == LayoutDirection.Rtl
    val n = steps.size
    var step by remember { mutableIntStateOf(if (initialStep >= 0) initialStep else steps.indexOfFirst { !state.granted(it.kind) }.let { if (it < 0) n else it }) }
    val done = step >= n
    val currentGranted = !done && state.granted(steps[step].kind)
    LaunchedEffect(step, currentGranted) {
        if (!done && currentGranted) { delay(1500); step++ }
        else if (done) { delay(1600); actions.finishOnboarding() }
    }
    Column(modifier.fillMaxSize().statusBarsPadding().navigationBarsPadding().padding(horizontal = 24.dp)) {
        Row(Modifier.fillMaxWidth().padding(top = 18.dp), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.SpaceBetween) {
            AppMark(40.dp)
            Dots(step.coerceAtMost(n - 1), n, allDone = done)
            Box(Modifier.size(40.dp))
        }
        AnimatedContent(
            step,
            modifier = Modifier.weight(1f).fillMaxWidth(),
            transitionSpec = {
                val dir = if (rtl) -1 else 1
                (slideInHorizontally(spring(0.9f, 380f)) { dir * it / 3 } + fadeIn(tween(240))) togetherWith
                    (slideOutHorizontally(tween(200)) { -dir * it / 3 } + fadeOut(tween(140)))
            },
            label = "onbStep",
        ) { s ->
            if (s >= n) DonePage() else StepPage(steps[s], state.granted(steps[s].kind), actions, s, onSkip = { step = s + 1 })
        }
    }
}

@Composable
private fun Dots(current: Int, n: Int, allDone: Boolean) {
    Row(horizontalArrangement = Arrangement.spacedBy(6.dp), verticalAlignment = Alignment.CenterVertically) {
        for (i in 0 until n) {
            val active = i == current && !allDone
            val w by animateDpAsState(if (active) 22.dp else 6.dp, spring(0.82f, 380f), label = "dotW")
            val c by animateColorAsState(if (active || i < current || allDone) HandsColors.pill else HandsColors.strokeStrong, tween(220), label = "dotC")
            Box(Modifier.size(w, 6.dp).background(c, CircleShape))
        }
    }
}

@Composable
private fun StepPage(step: Step, granted: Boolean, actions: UiActions, index: Int, onSkip: () -> Unit) {
    Column(Modifier.fillMaxSize(), horizontalAlignment = Alignment.CenterHorizontally) {
        Column(Modifier.weight(1f).fillMaxWidth(), horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.Center) {
            BigIcon(step.icon, granted, Modifier.enter(0))
            Box(Modifier.height(30.dp))
            Text(stringResource(step.title), style = HandsType.title.copy(fontSize = 28.sp), textAlign = TextAlign.Center, modifier = Modifier.enter(1))
            if (step.tag != null) Text(
                stringResource(step.tag),
                style = HandsType.caption.copy(color = if (index == 0) HandsColors.warning else HandsColors.textTertiary, fontWeight = FontWeight.Medium),
                modifier = Modifier.padding(top = 8.dp).enter(2),
            )
            Text(
                stringResource(step.why), style = HandsType.body.copy(color = HandsColors.textSecondary), textAlign = TextAlign.Center,
                modifier = Modifier.padding(top = 12.dp, start = 12.dp, end = 12.dp).enter(2),
            )
        }
        Column(Modifier.fillMaxWidth().padding(bottom = 18.dp).enter(3), horizontalAlignment = Alignment.CenterHorizontally) {
            PrimaryPill(stringResource(R.string.grant), { actions.grant(step.kind) }, enabled = !granted)
            Box(Modifier.height(56.dp), contentAlignment = Alignment.Center) {
                if (index != 0 && !granted) {
                    Box(Modifier.clip(HandsShapes.pill).pressable(onClick = onSkip).padding(horizontal = 20.dp, vertical = 10.dp)) {
                        Text(stringResource(R.string.skip), style = HandsType.label.copy(color = HandsColors.textSecondary, fontSize = 15.sp))
                    }
                }
            }
        }
    }
}

@Composable
private fun BigIcon(icon: ImageVector, granted: Boolean, modifier: Modifier = Modifier) {
    val glow = if (granted) HandsColors.success else Color(0xFF6C8CFF)
    Box(modifier.size(220.dp), contentAlignment = Alignment.Center) {
        Canvas(Modifier.size(220.dp)) {
            val c = Offset(size.width / 2, size.height / 2)
            drawCircle(Brush.radialGradient(listOf(glow.copy(alpha = 0.20f), Color.Transparent), c, size.width / 2), size.width / 2, c)
            drawCircle(Color.White.copy(alpha = 0.05f), 78.dp.toPx(), c, style = androidx.compose.ui.graphics.drawscope.Stroke(1.dp.toPx()))
        }
        Box(
            Modifier.size(132.dp).clip(CircleShape).let { if (granted) it else it.background(HandsColors.surfaceRaised).border(1.dp, HandsColors.strokeStrong, CircleShape) },
            contentAlignment = Alignment.Center,
        ) {
            AnimatedContent(
                granted,
                transitionSpec = { (fadeIn(tween(180)) + scaleIn(initialScale = 0.6f)) togetherWith (fadeOut(tween(120)) + scaleOut(targetScale = 0.6f)) },
                label = "bigIcon",
            ) { g ->
                if (g) AnimatedCheck(true, 132.dp) else Icon(icon, null, tint = HandsColors.textPrimary, modifier = Modifier.size(52.dp))
            }
        }
    }
}

@Composable
private fun DonePage() {
    Column(Modifier.fillMaxSize(), horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.Center) {
        val motion = LocalMotionEnabled.current
        Box(Modifier.size(220.dp), contentAlignment = Alignment.Center) {
            Canvas(Modifier.size(220.dp)) {
                val c = Offset(size.width / 2, size.height / 2)
                drawCircle(Brush.radialGradient(listOf(HandsColors.success.copy(alpha = 0.22f), Color.Transparent), c, size.width / 2), size.width / 2, c)
            }
            AnimatedCheck(true, 132.dp)
        }
        Box(Modifier.height(24.dp))
        Text(stringResource(R.string.onb_done), style = HandsType.title.copy(fontSize = 28.sp), textAlign = TextAlign.Center, modifier = Modifier.enter(1))
    }
}
