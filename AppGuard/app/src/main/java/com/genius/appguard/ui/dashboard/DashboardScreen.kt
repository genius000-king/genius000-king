package com.genius.appguard.ui.dashboard

import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.animateContentSize
import androidx.compose.animation.expandVertically
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.shrinkVertically
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Add
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import com.genius.appguard.domain.model.BlockRule
import com.genius.appguard.domain.model.MatchStrategy
import com.genius.appguard.ui.components.AppIcon
import com.genius.appguard.ui.components.GhostPillButton
import com.genius.appguard.ui.components.GlassCard
import com.genius.appguard.ui.components.GuardSwitch
import com.genius.appguard.ui.components.HairlineDivider
import com.genius.appguard.ui.components.LiveDot
import com.genius.appguard.ui.components.PrimaryPillButton
import com.genius.appguard.ui.components.SectionLabel
import com.genius.appguard.ui.components.ShapeGlyph
import com.genius.appguard.ui.components.ShieldMark
import com.genius.appguard.ui.components.StatTile
import com.genius.appguard.ui.components.rememberAppIcon
import com.genius.appguard.ui.main.AppRules
import com.genius.appguard.ui.main.DashboardState
import com.genius.appguard.ui.permissions.PermissionCard
import com.genius.appguard.ui.theme.Palette

@Composable
fun DashboardScreen(
    state: DashboardState,
    contentPadding: PaddingValues,
    onToggleProtection: (Boolean) -> Unit,
    onToggleRule: (String, Boolean) -> Unit,
    onOpenRule: (BlockRule) -> Unit,
    onNewRule: () -> Unit,
    onAddForApp: (packageName: String, label: String) -> Unit,
    onCancelPick: () -> Unit,
    onResumePick: () -> Unit,
) {
    LazyColumn(
        contentPadding = contentPadding,
        verticalArrangement = Arrangement.spacedBy(14.dp),
        modifier = Modifier.fillMaxWidth(),
    ) {
        if (!state.serviceConnected) {
            item(key = "perm") { PermissionCard(state.serviceEnabledInSettings, Modifier.animateItem()) }
        }
        state.pickRequest?.let { pick ->
            item(key = "pick") {
                PickBanner(pick.appLabel, onResumePick, onCancelPick, Modifier.animateItem())
            }
        }
        item(key = "status") { StatusCard(state, onToggleProtection, Modifier.animateItem()) }
        item(key = "new") {
            PrimaryPillButton("قاعدة جديدة", onNewRule, Modifier.fillMaxWidth().animateItem(), icon = Icons.Filled.Add)
        }
        if (state.groups.isEmpty()) {
            item(key = "empty") { EmptyState(Modifier.animateItem()) }
        } else {
            item(key = "label") { SectionLabel("القواعد", Modifier.padding(top = 8.dp).animateItem()) }
            items(state.groups, key = { it.packageName }) { group ->
                AppRulesCard(group, onToggleRule, onOpenRule, { onAddForApp(group.packageName, group.appLabel) }, Modifier.animateItem())
            }
        }
    }
}

@Composable
private fun StatusCard(state: DashboardState, onToggle: (Boolean) -> Unit, modifier: Modifier) {
    GlassCard(modifier.fillMaxWidth()) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.weight(1f)) {
                Text("الحماية", style = MaterialTheme.typography.titleLarge, color = Palette.TextPrimary)
                Spacer(Modifier.height(2.dp))
                Row(verticalAlignment = Alignment.CenterVertically) {
                    val (color, text) = when {
                        !state.serviceConnected -> Palette.Danger to "الخدمة غير مفعّلة"
                        !state.settings.protectionEnabled -> Palette.Amber to "متوقفة مؤقتاً"
                        state.activeRules == 0 -> Palette.TextTertiary to "لا توجد قواعد مفعّلة"
                        else -> Palette.Live to "تعمل الآن"
                    }
                    LiveDot(color, 8.dp)
                    Spacer(Modifier.width(8.dp))
                    Text(text, style = MaterialTheme.typography.bodyMedium, color = Palette.TextSecondary)
                }
            }
            GuardSwitch(state.settings.protectionEnabled, onToggle)
        }
        Spacer(Modifier.height(18.dp))
        Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            StatTile("قواعد مفعّلة", state.activeRules.toString(), Modifier.weight(1f))
            StatTile("تطبيقات محمية", state.protectedApps.toString(), Modifier.weight(1f))
        }
        Spacer(Modifier.height(12.dp))
        Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            StatTile("محاولات محجوبة", state.blockedAttempts.toString(), Modifier.weight(1f))
            StatTile(
                "الخدمة", if (state.serviceConnected) "متصلة" else "متوقفة", Modifier.weight(1f),
                accent = if (state.serviceConnected) Palette.Live else Palette.Danger,
            )
        }
        Spacer(Modifier.height(14.dp))
        Text(
            "الطبقة تُرسم فوق العنصر نفسه وتتبعه عند التمرير وتغيّر حجم الشاشة. تختفي تلقائياً عند ظهور لوحة المفاتيح فوقه.",
            style = MaterialTheme.typography.bodySmall, color = Palette.TextTertiary,
        )
    }
}

@Composable
private fun PickBanner(appLabel: String, onResume: () -> Unit, onCancel: () -> Unit, modifier: Modifier) {
    GlassCard(modifier.fillMaxWidth()) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            LiveDot(Palette.Danger, 9.dp)
            Spacer(Modifier.width(10.dp))
            Column(Modifier.weight(1f)) {
                Text("وضع التحديد نشط", style = MaterialTheme.typography.titleMedium, color = Palette.TextPrimary)
                Text("افتح $appLabel واضغط «تحديد» من الكبسولة العائمة", style = MaterialTheme.typography.bodySmall, color = Palette.TextSecondary)
            }
        }
        Spacer(Modifier.height(14.dp))
        Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
            PrimaryPillButton("فتح $appLabel", onResume, Modifier.weight(1f))
            GhostPillButton("إلغاء", onCancel)
        }
    }
}

@Composable
private fun AppRulesCard(
    group: AppRules,
    onToggleRule: (String, Boolean) -> Unit,
    onOpenRule: (BlockRule) -> Unit,
    onAdd: () -> Unit,
    modifier: Modifier,
) {
    GlassCard(modifier.fillMaxWidth().animateContentSize(), contentPadding = PaddingValues(vertical = 18.dp)) {
        Row(Modifier.padding(horizontal = 20.dp), verticalAlignment = Alignment.CenterVertically) {
            AppIcon(rememberAppIcon(group.packageName), 46.dp)
            Spacer(Modifier.width(14.dp))
            Column(Modifier.weight(1f)) {
                Text(group.appLabel, style = MaterialTheme.typography.titleMedium, color = Palette.TextPrimary, maxLines = 1, overflow = TextOverflow.Ellipsis)
                Text(
                    "${group.rules.count { it.enabled }} من ${group.rules.size} مفعّلة",
                    style = MaterialTheme.typography.bodySmall, color = Palette.TextSecondary,
                )
            }
            Box(
                Modifier.size(40.dp).clip(CircleShape).border(1.dp, Palette.HairlineStrong, CircleShape).clickable(onClick = onAdd),
                contentAlignment = Alignment.Center,
            ) { Icon(Icons.Filled.Add, "إضافة عنصر", tint = Palette.TextPrimary, modifier = Modifier.size(20.dp)) }
        }
        Spacer(Modifier.height(12.dp))
        group.rules.forEachIndexed { index, rule ->
            if (index > 0) HairlineDivider(Modifier.padding(horizontal = 20.dp))
            RuleRow(rule, { onToggleRule(rule.id, it) }, { onOpenRule(rule) })
        }
    }
}

@Composable
private fun RuleRow(rule: BlockRule, onToggle: (Boolean) -> Unit, onOpen: () -> Unit) {
    Row(
        Modifier.fillMaxWidth().clickable(onClick = onOpen).padding(horizontal = 20.dp, vertical = 14.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        val tint = Color(rule.style.color.argb)
        Box(
            Modifier.size(40.dp).clip(RoundedCornerShape(14.dp)).background(Palette.Tile).border(1.dp, Palette.Hairline, RoundedCornerShape(14.dp)),
            contentAlignment = Alignment.Center,
        ) { ShapeGlyph(rule.style.shape, if (rule.enabled) tint else Palette.TextTertiary, size = 20.dp) }
        Spacer(Modifier.width(14.dp))
        Column(Modifier.weight(1f)) {
            Text(rule.name, style = MaterialTheme.typography.titleSmall, color = if (rule.enabled) Palette.TextPrimary else Palette.TextSecondary, maxLines = 1, overflow = TextOverflow.Ellipsis)
            val how = when (rule.signature.strategy) {
                MatchStrategy.VIEW_ID -> "بالمعرّف"
                MatchStrategy.LABEL -> "بالنص"
                MatchStrategy.STRUCTURE -> "بالموضع"
            }
            Text("مطابقة $how · ${rule.blockedCount} محاولة", style = MaterialTheme.typography.bodySmall, color = Palette.TextTertiary)
        }
        Spacer(Modifier.width(12.dp))
        GuardSwitch(rule.enabled, onToggle)
    }
}

@Composable
private fun EmptyState(modifier: Modifier) {
    Column(modifier.fillMaxWidth().padding(vertical = 36.dp), horizontalAlignment = Alignment.CenterHorizontally) {
        Box(contentAlignment = Alignment.Center) {
            Canvas(Modifier.size(140.dp)) {
                for (i in 1..3) drawCircle(Color.White.copy(alpha = 0.05f / i), radius = size.minDimension / 2f * (i / 3f), style = Stroke(1.dp.toPx()))
                drawCircle(Color.White.copy(alpha = 0.04f), radius = size.minDimension / 5f, center = Offset(size.width / 2, size.height / 2))
            }
            ShieldMark(size = 46.dp)
        }
        Spacer(Modifier.height(10.dp))
        Text("لا توجد قواعد بعد", style = MaterialTheme.typography.titleLarge, color = Palette.TextPrimary)
        Spacer(Modifier.height(6.dp))
        Text(
            "اختر تطبيقاً، افتح الشاشة التي تريدها، ثم المس العنصر الذي تريد قفله.",
            style = MaterialTheme.typography.bodyMedium, color = Palette.TextSecondary, textAlign = TextAlign.Center,
            modifier = Modifier.padding(horizontal = 28.dp),
        )
    }
}
