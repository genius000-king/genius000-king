package com.genius.appguard.ui.main

import android.widget.Toast
import androidx.activity.compose.BackHandler
import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.core.animateDpAsState
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.slideInHorizontally
import androidx.compose.animation.slideOutHorizontally
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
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
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Info
import androidx.compose.material.icons.filled.Menu
import androidx.compose.material.icons.filled.Settings
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.blur
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.genius.appguard.BuildConfig
import com.genius.appguard.domain.model.BlockRule
import com.genius.appguard.ui.apps.AppsScreen
import com.genius.appguard.ui.components.AmbientBackground
import com.genius.appguard.ui.components.AppIcon
import com.genius.appguard.ui.components.BottomPanel
import com.genius.appguard.ui.components.CircleIconButton
import com.genius.appguard.ui.components.FloatingDialog
import com.genius.appguard.ui.components.HairlineDivider
import com.genius.appguard.ui.components.PrimaryPillButton
import com.genius.appguard.ui.components.SegmentedPill
import com.genius.appguard.ui.components.ShieldMark
import com.genius.appguard.ui.components.rememberAppIcon
import com.genius.appguard.ui.dashboard.DashboardScreen
import com.genius.appguard.ui.editor.RuleEditorContent
import com.genius.appguard.ui.permissions.SystemScreens
import com.genius.appguard.ui.theme.Palette

private data class PickTarget(val packageName: String, val label: String)

@Composable
fun AppGuardRoot(vm: MainViewModel) {
    val context = LocalContext.current
    val state by vm.state.collectAsStateWithLifecycle()
    val apps by vm.apps.collectAsStateWithLifecycle()
    val createdRuleId by vm.createdRuleId.collectAsStateWithLifecycle()

    var tab by rememberSaveable { mutableStateOf(0) }
    var editingRuleId by rememberSaveable { mutableStateOf<String?>(null) }
    var pickTarget by remember { mutableStateOf<PickTarget?>(null) }
    var menuOpen by remember { mutableStateOf(false) }

    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) { vm.refresh(context) }
    // Coming back from the target app right after picking: open the new rule for fine-tuning.
    LaunchedEffect(createdRuleId) {
        val id = createdRuleId ?: return@LaunchedEffect
        tab = 0
        pickTarget = null
        editingRuleId = id
        vm.consumeCreatedRule()
    }
    BackHandler(enabled = tab != 0) { tab = 0 }

    val editingRule: BlockRule? = editingRuleId?.let { id -> state.allRules.firstOrNull { it.id == id } }
    // Keep the last rule around so the dialog can animate out with content.
    var lastRule by remember { mutableStateOf<BlockRule?>(null) }
    if (editingRule != null) lastRule = editingRule
    val overlayOpen = editingRule != null || pickTarget != null || menuOpen
    val blur by animateDpAsState(if (overlayOpen) 14.dp else 0.dp, tween(300), label = "blur")

    val bottomInset = WindowInsets.navigationBars.asPaddingValues().calculateBottomPadding()
    val listPadding = PaddingValues(start = 16.dp, end = 16.dp, top = 8.dp, bottom = 24.dp + bottomInset)

    AmbientBackground {
        Column(Modifier.fillMaxSize().blur(blur)) {
            TopBar(tab, { tab = it }, { menuOpen = true })
            AnimatedContent(
                targetState = tab,
                transitionSpec = {
                    val dir = if (targetState > initialState) -1 else 1
                    (fadeIn(tween(260)) + slideInHorizontally(tween(320)) { it / 6 * dir }) togetherWith
                        (fadeOut(tween(180)) + slideOutHorizontally(tween(260)) { -it / 6 * dir })
                },
                label = "tabs",
            ) { page ->
                if (page == 0) {
                    DashboardScreen(
                        state = state,
                        contentPadding = listPadding,
                        onToggleProtection = vm::setProtection,
                        onToggleRule = { id, on -> vm.setRuleEnabled(id, on) },
                        onOpenRule = { editingRuleId = it.id },
                        onNewRule = { tab = 1 },
                        onAddForApp = { pkg, label -> pickTarget = PickTarget(pkg, label) },
                        onCancelPick = vm::cancelPicking,
                        onResumePick = {
                            state.pickRequest?.let { vm.startPicking(context, it.packageName, it.appLabel) }
                        },
                    )
                } else {
                    AppsScreen(
                        apps = apps,
                        ruleCounts = state.groups.associate { it.packageName to it.rules.size },
                        contentPadding = listPadding,
                        onAppClick = { pickTarget = PickTarget(it.packageName, it.label) },
                    )
                }
            }
        }

        FloatingDialog(
            visible = editingRule != null,
            title = "تعديل القاعدة",
            subtitle = lastRule?.appLabel,
            onDismiss = { editingRuleId = null },
        ) {
            lastRule?.let { rule ->
                RuleEditorContent(
                    rule = rule,
                    onSave = { vm.saveRule(it); editingRuleId = null },
                    onCancel = { editingRuleId = null },
                    onDelete = { vm.deleteRule(rule.id); editingRuleId = null },
                )
            }
        }

        var lastTarget by remember { mutableStateOf<PickTarget?>(null) }
        if (pickTarget != null) lastTarget = pickTarget
        BottomPanel(
            visible = pickTarget != null,
            title = "تحديد عنصر",
            subtitle = lastTarget?.label,
            onDismiss = { pickTarget = null },
        ) {
            lastTarget?.let { target ->
                PickStartContent(
                    target = target,
                    serviceReady = state.serviceConnected,
                    onStart = {
                        if (!state.serviceConnected) {
                            SystemScreens.openAccessibilitySettings(context)
                        } else if (vm.startPicking(context, target.packageName, target.label)) {
                            pickTarget = null
                        } else {
                            Toast.makeText(context, "تعذّر فتح التطبيق", Toast.LENGTH_SHORT).show()
                        }
                    },
                )
            }
        }

        BottomPanel(visible = menuOpen, title = "AppGuard", subtitle = "الإصدار ${BuildConfig.VERSION_NAME}", onDismiss = { menuOpen = false }) {
            MenuRow(Icons.Filled.Settings, "إعدادات إمكانية الوصول") { SystemScreens.openAccessibilitySettings(context) }
            HairlineDivider()
            MenuRow(Icons.Filled.Info, "معلومات التطبيق والأذونات") { SystemScreens.openAppInfo(context) }
            Spacer(Modifier.height(12.dp))
            Text(
                "كل شيء يعمل محلياً على جهازك. AppGuard لا يتصل بالإنترنت ولا يجمع أي بيانات.",
                style = MaterialTheme.typography.bodySmall, color = Palette.TextTertiary, modifier = Modifier.padding(horizontal = 4.dp),
            )
        }
    }
}

@Composable
private fun TopBar(tab: Int, onTab: (Int) -> Unit, onMenu: () -> Unit) {
    Row(
        Modifier
            .statusBarsPadding()
            .padding(horizontal = 16.dp, vertical = 10.dp)
            .fillMaxWidth()
            .clip(CircleShape)
            .background(Color(0x99141414))
            .border(1.dp, Palette.Hairline, CircleShape)
            .padding(start = 8.dp, end = 8.dp, top = 8.dp, bottom = 8.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Box(
            Modifier.size(42.dp).clip(RoundedCornerShape(13.dp))
                .background(Brush.linearGradient(listOf(Color(0xFF2A2A2A), Color(0xFF151515))))
                .border(1.dp, Palette.HairlineStrong, RoundedCornerShape(13.dp)),
            contentAlignment = Alignment.Center,
        ) { ShieldMark(size = 24.dp) }
        Spacer(Modifier.width(8.dp))
        Text("AppGuard", style = MaterialTheme.typography.titleMedium, color = Palette.TextPrimary, maxLines = 1)
        Spacer(Modifier.width(10.dp))
        SegmentedPill(listOf("الحماية", "التطبيقات"), tab, onTab, Modifier.weight(1f))
        Spacer(Modifier.width(6.dp))
        CircleIconButton(Icons.Filled.Menu, "القائمة", onMenu, size = 46.dp)
    }
}

@Composable
private fun PickStartContent(target: PickTarget, serviceReady: Boolean, onStart: () -> Unit) {
    Row(verticalAlignment = Alignment.CenterVertically) {
        AppIcon(rememberAppIcon(target.packageName, 56.dp), 56.dp)
        Spacer(Modifier.width(14.dp))
        Text(target.label, style = MaterialTheme.typography.titleLarge, color = Palette.TextPrimary)
    }
    Spacer(Modifier.height(18.dp))
    Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
        Step(1, "سيُفتح ${target.label} وتظهر كبسولة AppGuard في الأعلى.")
        Step(2, "تنقّل إلى الشاشة التي فيها العنصر، ثم اضغط «تحديد».")
        Step(3, "المس العنصر، عدّل الاختيار بـ «أكبر/أصغر»، ثم «حظر».")
    }
    Spacer(Modifier.height(22.dp))
    PrimaryPillButton(if (serviceReady) "ابدأ التحديد" else "فعّل الخدمة أولاً", onStart, Modifier.fillMaxWidth())
}

@Composable
private fun Step(n: Int, text: String) {
    Row(verticalAlignment = Alignment.CenterVertically) {
        Box(Modifier.size(30.dp).clip(CircleShape).border(1.dp, Palette.HairlineStrong, CircleShape), contentAlignment = Alignment.Center) {
            Text("$n", style = MaterialTheme.typography.labelLarge, color = Palette.TextPrimary)
        }
        Spacer(Modifier.width(12.dp))
        Text(text, style = MaterialTheme.typography.bodyMedium, color = Palette.TextSecondary, modifier = Modifier.weight(1f))
    }
}

@Composable
private fun MenuRow(icon: ImageVector, text: String, onClick: () -> Unit) {
    Row(
        Modifier.fillMaxWidth().clip(RoundedCornerShape(18.dp)).clickable(onClick = onClick).padding(horizontal = 6.dp, vertical = 18.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Icon(icon, null, tint = Palette.TextSecondary, modifier = Modifier.size(24.dp))
        Spacer(Modifier.width(16.dp))
        Text(text, style = MaterialTheme.typography.titleMedium, color = Palette.TextPrimary)
    }
}
