package com.genius.appguard.ui.editor

import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import androidx.compose.ui.viewinterop.AndroidView
import com.genius.appguard.domain.model.BlockRule
import com.genius.appguard.domain.model.MatchStrategy
import com.genius.appguard.domain.model.OverlayShape
import com.genius.appguard.domain.model.ShieldColor
import com.genius.appguard.service.overlay.ShieldView
import com.genius.appguard.ui.components.ColorDot
import com.genius.appguard.ui.components.GhostPillButton
import com.genius.appguard.ui.components.GuardSlider
import com.genius.appguard.ui.components.GuardTextField
import com.genius.appguard.ui.components.KeyValueRow
import com.genius.appguard.ui.components.PrimaryPillButton
import com.genius.appguard.ui.components.SegmentedPill
import com.genius.appguard.ui.components.SelectableTile
import com.genius.appguard.ui.components.ShapeGlyph
import com.genius.appguard.ui.components.SwitchRow
import com.genius.appguard.ui.theme.Palette
import kotlin.math.roundToInt

/** Body of the rule dialog. Edits a local draft; nothing is saved until "حفظ". */
@Composable
fun RuleEditorContent(rule: BlockRule, onSave: (BlockRule) -> Unit, onCancel: () -> Unit, onDelete: () -> Unit) {
    var draft by remember(rule.id) { mutableStateOf(rule) }
    var tab by remember(rule.id) { mutableIntStateOf(0) }
    var confirmDelete by remember(rule.id) { mutableStateOf(false) }

    SegmentedPill(listOf("عام", "الشكل", "الرسالة"), tab, { tab = it }, Modifier.fillMaxWidth())
    Spacer(Modifier.height(18.dp))
    Box(Modifier.heightIn(max = 470.dp)) {
        AnimatedContent(tab, transitionSpec = { fadeIn() togetherWith fadeOut() }, label = "editorTab") { page ->
            Column(Modifier.verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                when (page) {
                    0 -> GeneralPage(draft, { draft = it }, confirmDelete, { if (confirmDelete) onDelete() else confirmDelete = true })
                    1 -> AppearancePage(draft) { draft = it }
                    else -> MessagePage(draft) { draft = it }
                }
            }
        }
    }
    Spacer(Modifier.height(18.dp))
    Row(horizontalArrangement = Arrangement.spacedBy(12.dp), verticalAlignment = Alignment.CenterVertically) {
        PrimaryPillButton("حفظ", { onSave(draft.copy(name = draft.name.ifBlank { rule.name })) }, Modifier.weight(1f))
        GhostPillButton("إلغاء", onCancel)
    }
}

@Composable
private fun GeneralPage(draft: BlockRule, update: (BlockRule) -> Unit, confirmDelete: Boolean, onDelete: () -> Unit) {
    GuardTextField("اسم القاعدة", draft.name, { update(draft.copy(name = it.take(40))) }, Modifier.fillMaxWidth())
    SwitchRow("القاعدة مفعّلة", draft.enabled, { update(draft.copy(enabled = it)) })
    SwitchRow(
        "حظر كل العناصر المتشابهة", draft.matchAll, { update(draft.copy(matchAll = it)) },
        subtitle = "مفيد للقوائم: يقفل كل صف يحمل نفس المعرّف بدلاً من عنصر واحد.",
    )
    val sig = draft.signature
    Column(
        Modifier.fillMaxWidth().clip(RoundedCornerShape(24.dp)).background(Palette.Tile).border(1.dp, Palette.Hairline, RoundedCornerShape(24.dp)).padding(18.dp),
    ) {
        Text("كيف يتعرّف على العنصر", style = MaterialTheme.typography.labelMedium, color = Palette.TextTertiary)
        Spacer(Modifier.height(8.dp))
        KeyValueRow("الطريقة", when (sig.strategy) {
            MatchStrategy.VIEW_ID -> "المعرّف (الأقوى)"
            MatchStrategy.LABEL -> "النص / الوصف"
            MatchStrategy.STRUCTURE -> "الموضع في الشجرة"
        })
        sig.viewId?.let { KeyValueRow("المعرّف", it.substringAfter(":id/"), code = true) }
        (sig.contentDescription ?: sig.text)?.let { KeyValueRow("النص", it.take(32)) }
        sig.className?.let { KeyValueRow("النوع", it.substringAfterLast('.'), code = true) }
        KeyValueRow("التطبيق", draft.packageName, code = true)
    }
    GhostPillButton(
        if (confirmDelete) "اضغط مرة أخرى للتأكيد" else "حذف القاعدة",
        onDelete, Modifier.fillMaxWidth(), color = Palette.Danger,
    )
}

@Composable
private fun AppearancePage(draft: BlockRule, update: (BlockRule) -> Unit) {
    val style = draft.style
    ShieldPreview(draft)
    Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
        listOf(OverlayShape.CIRCLE to "دائرة", OverlayShape.ROUNDED to "مربع", OverlayShape.CROSS to "علامة X").forEach { (shape, label) ->
            SelectableTile(style.shape == shape, { update(draft.copy(style = style.copy(shape = shape))) }, Modifier.weight(1f)) {
                Column(horizontalAlignment = Alignment.CenterHorizontally) {
                    ShapeGlyph(shape, Palette.TextPrimary, size = 26.dp)
                    Spacer(Modifier.height(8.dp))
                    Text(label, style = MaterialTheme.typography.labelLarge, color = Palette.TextPrimary)
                }
            }
        }
    }
    Row(Modifier.fillMaxWidth().padding(vertical = 4.dp), horizontalArrangement = Arrangement.SpaceEvenly) {
        ShieldColor.entries.forEach { c ->
            ColorDot(Color(c.argb), style.color == c) { update(draft.copy(style = style.copy(color = c))) }
        }
    }
    GuardSlider(
        "الشفافية", "${(style.opacity * 100).roundToInt()}%",
        (style.opacity - 0.15f) / 0.85f,
        { update(draft.copy(style = style.copy(opacity = 0.15f + it * 0.85f))) },
        Modifier.fillMaxWidth(),
    )
    GuardSlider(
        "الحجم الإضافي", "${style.paddingDp} dp",
        style.paddingDp / 24f,
        { update(draft.copy(style = style.copy(paddingDp = (it * 24).roundToInt()))) },
        Modifier.fillMaxWidth(), steps = 24,
    )
}

@Composable
private fun MessagePage(draft: BlockRule, update: (BlockRule) -> Unit) {
    val style = draft.style
    SwitchRow("إظهار رسالة عند المحاولة", style.showMessage, { update(draft.copy(style = style.copy(showMessage = it))) })
    GuardTextField(
        "نص الرسالة", style.message, { update(draft.copy(style = style.copy(message = it.take(80)))) },
        Modifier.fillMaxWidth(), singleLine = false, placeholder = "هذا الإجراء غير مصرح به",
    )
    SwitchRow("اهتزاز خفيف", style.vibrate, { update(draft.copy(style = style.copy(vibrate = it))) })
    Text(
        "تظهر الرسالة كفقاعة صغيرة قرب العنصر لمدة ثانيتين تقريباً، ولا تمنع استخدام بقية التطبيق.",
        style = MaterialTheme.typography.bodySmall, color = Palette.TextTertiary, modifier = Modifier.padding(horizontal = 4.dp),
    )
}

/** Live preview using the very same View that is drawn over other apps. Tap it to feel the pulse. */
@Composable
private fun ShieldPreview(rule: BlockRule) {
    val shape = RoundedCornerShape(24.dp)
    Box(
        Modifier.fillMaxWidth().height(150.dp).clip(shape).background(Color(0xFF0E0E0E)).border(1.dp, Palette.Hairline, shape),
        contentAlignment = Alignment.Center,
    ) {
        // Fake "app button" underneath to give the shield context.
        Box(Modifier.size(width = 150.dp, height = 56.dp).clip(RoundedCornerShape(18.dp)).background(Color(0xFF1F2A24)), contentAlignment = Alignment.Center) {
            Text("زر في التطبيق", style = MaterialTheme.typography.labelLarge, color = Color(0xFF9FD8B4))
        }
        val pad = rule.style.paddingDp.dp
        AndroidView(
            factory = { ShieldView(it) {} },
            update = { it.style = rule.style },
            modifier = Modifier.size(width = 150.dp + pad * 2, height = 56.dp + pad * 2),
        )
        Text(
            "جرّب الضغط", style = MaterialTheme.typography.labelSmall, color = Palette.TextTertiary,
            modifier = Modifier.align(Alignment.BottomCenter).padding(bottom = 8.dp),
        )
    }
}
