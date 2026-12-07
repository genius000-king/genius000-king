package com.genius.appguard.ui.home

import android.os.Build
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.spring
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.scaleIn
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.asPaddingValues
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.navigationBars
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBars
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Add
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.scale
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import com.genius.appguard.domain.model.BlockRule
import com.genius.appguard.ui.components.AppIcon
import com.genius.appguard.ui.components.GuardSwitch
import com.genius.appguard.ui.components.HairlineDivider
import com.genius.appguard.ui.components.LiveDot
import com.genius.appguard.ui.components.ShieldMark
import com.genius.appguard.ui.components.rememberAppIcon
import com.genius.appguard.ui.main.DashboardState
import com.genius.appguard.ui.permissions.SystemScreens
import com.genius.appguard.ui.theme.Palette

/**
 * One screen: a big shield you tap to arm/disarm, a plain list of what is locked,
 * and a round "+" to lock something new.
 */
@Composable
fun HomeScreen(
    state: DashboardState,
    onToggleProtection: (Boolean) -> Unit,
    onToggleRule: (String, Boolean) -> Unit,
    onOpenRule: (BlockRule) -> Unit,
    onAdd: () -> Unit,
    onCancelPick: () -> Unit,
) {
    val top = WindowInsets.statusBars.asPaddingValues().calculateTopPadding()
    val bottom = WindowInsets.navigationBars.asPaddingValues().calculateBottomPadding()
    val rules = state.allRules
    Box(Modifier.fillMaxSize()) {
        LazyColumn(Modifier.fillMaxSize(), contentPadding = PaddingValues(start = 22.dp, end = 22.dp, top = top + 28.dp, bottom = bottom + 120.dp)) {
            item(key = "hero") { Hero(state, onToggleProtection) }
            state.pickRequest?.let { pick ->
                item(key = "pick") {
                    Row(Modifier.fillMaxWidth().padding(top = 20.dp).animateItem(), verticalAlignment = Alignment.CenterVertically) {
                        LiveDot(Palette.Danger, 7.dp)
                        Spacer(Modifier.width(10.dp))
                        Text("التحديد جارٍ في ${pick.appLabel}", style = MaterialTheme.typography.bodyMedium, color = Palette.TextSecondary, modifier = Modifier.weight(1f))
                        Text("إلغاء", style = MaterialTheme.typography.labelLarge, color = Palette.TextPrimary, modifier = Modifier.clip(CircleShape).clickable(onClick = onCancelPick).padding(10.dp))
                    }
                }
            }
            if (rules.isEmpty()) {
                item(key = "empty") {
                    Text(
                        "لا شيء مقفل بعد.\nاضغط + واختر تطبيقاً، ثم المس الزر الذي تريد قفله.",
                        style = MaterialTheme.typography.bodyMedium, color = Palette.TextTertiary, textAlign = TextAlign.Center,
                        modifier = Modifier.fillMaxWidth().padding(top = 48.dp).animateItem(),
                    )
                }
            } else {
                item(key = "title") {
                    Text("مقفل", style = MaterialTheme.typography.labelLarge, color = Palette.TextTertiary, modifier = Modifier.padding(top = 40.dp, bottom = 6.dp).animateItem())
                }
                items(rules, key = { it.id }) { rule ->
                    Column(Modifier.animateItem()) {
                        RuleRow(rule, { onToggleRule(rule.id, it) }, { onOpenRule(rule) })
                        if (rule != rules.last()) HairlineDivider()
                    }
                }
            }
        }
        AddButton(onAdd, Modifier.align(Alignment.BottomCenter).navigationBarsPadding().padding(bottom = 24.dp))
    }
}

@Composable
private fun Hero(state: DashboardState, onToggle: (Boolean) -> Unit) {
    val context = LocalContext.current
    val ready = state.serviceConnected
    val on = ready && state.settings.protectionEnabled
    val interaction = remember { MutableInteractionSource() }
    val pressed by interaction.collectIsPressedAsState()
    val scale by animateFloatAsState(if (pressed) 0.95f else 1f, spring(dampingRatio = 0.5f, stiffness = 500f), label = "hero")
    val ring by animateColorAsState(if (on) Palette.Ivory else Color(0x33FFFFFF), tween(400), label = "ring")
    val glow by rememberInfiniteTransition(label = "glow").animateFloat(0.10f, 0.22f, infiniteRepeatable(tween(2400), RepeatMode.Reverse), label = "g")

    Column(Modifier.fillMaxWidth(), horizontalAlignment = Alignment.CenterHorizontally) {
        Box(
            Modifier
                .size(196.dp)
                .scale(scale)
                .clip(CircleShape)
                .clickable(interaction, indication = null) {
                    if (ready) onToggle(!state.settings.protectionEnabled) else SystemScreens.openAccessibilitySettings(context)
                },
            contentAlignment = Alignment.Center,
        ) {
            Canvas(Modifier.fillMaxSize()) {
                if (on) drawCircle(Brush.radialGradient(listOf(Palette.Ivory.copy(alpha = glow), Color.Transparent)), radius = size.minDimension / 2f)
                drawCircle(Color(0x0FFFFFFF), radius = size.minDimension * 0.36f)
                drawCircle(ring, radius = size.minDimension * 0.36f, style = Stroke(2.dp.toPx()))
            }
            ShieldMark(size = 54.dp, color = if (on) Palette.TextPrimary else Palette.TextTertiary, accent = if (on) Palette.Danger else Palette.TextTertiary)
        }
        Text(
            when {
                !ready -> "الخدمة غير مفعّلة"
                on -> "محمي"
                else -> "متوقف"
            },
            style = MaterialTheme.typography.headlineMedium, color = Palette.TextPrimary,
        )
        Spacer(Modifier.height(4.dp))
        Text(
            when {
                !ready -> "المس الدرع لفتح إعدادات إمكانية الوصول"
                else -> "${state.activeRules} عنصر مقفل · ${state.blockedAttempts} محاولة محجوبة"
            },
            style = MaterialTheme.typography.bodyMedium, color = Palette.TextSecondary,
        )
        AnimatedVisibility(!ready, enter = fadeIn(), exit = fadeOut()) {
            Column(horizontalAlignment = Alignment.CenterHorizontally, modifier = Modifier.padding(top = 18.dp)) {
                Text(
                    "يقرأ بنية الشاشة للتطبيقات التي تختارها فقط ليعرف مكان العنصر. لا إنترنت، ولا يضغط شيئاً نيابة عنك.",
                    style = MaterialTheme.typography.bodySmall, color = Palette.TextTertiary, textAlign = TextAlign.Center,
                )
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
                    Text(
                        "الخيار رمادي؟ اسمح بالإعدادات المقيدة",
                        style = MaterialTheme.typography.labelMedium, color = Palette.TextPrimary,
                        modifier = Modifier.padding(top = 8.dp).clip(CircleShape).clickable { SystemScreens.openAppInfo(context) }.padding(8.dp),
                    )
                }
            }
        }
    }
}

@Composable
private fun RuleRow(rule: BlockRule, onToggle: (Boolean) -> Unit, onOpen: () -> Unit) {
    Row(Modifier.fillMaxWidth().clickable(onClick = onOpen).padding(vertical = 14.dp), verticalAlignment = Alignment.CenterVertically) {
        AppIcon(rememberAppIcon(rule.packageName, 40.dp), 40.dp)
        Spacer(Modifier.width(14.dp))
        Column(Modifier.weight(1f)) {
            Text(rule.name, style = MaterialTheme.typography.titleSmall, color = if (rule.enabled) Palette.TextPrimary else Palette.TextTertiary, maxLines = 1, overflow = TextOverflow.Ellipsis)
            Text(
                rule.appLabel,
                style = MaterialTheme.typography.bodySmall, color = Palette.TextTertiary, maxLines = 1,
            )
        }
        Spacer(Modifier.width(12.dp))
        GuardSwitch(rule.enabled, onToggle)
    }
}

@Composable
private fun AddButton(onClick: () -> Unit, modifier: Modifier) {
    val interaction = remember { MutableInteractionSource() }
    val pressed by interaction.collectIsPressedAsState()
    val scale by animateFloatAsState(if (pressed) 0.9f else 1f, spring(dampingRatio = 0.5f, stiffness = 600f), label = "add")
    androidx.compose.animation.AnimatedVisibility(true, modifier, enter = scaleIn()) {
        Box(
            Modifier.size(68.dp).scale(scale).clip(CircleShape).background(Palette.Ivory)
                .clickable(interaction, indication = null, onClick = onClick),
            contentAlignment = Alignment.Center,
        ) { Icon(Icons.Filled.Add, "إضافة", tint = Palette.OnIvory, modifier = Modifier.size(30.dp)) }
    }
}
