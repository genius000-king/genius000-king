package com.genius.appguard.ui.editor

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.MaterialTheme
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
import androidx.compose.ui.unit.dp
import androidx.compose.ui.viewinterop.AndroidView
import com.genius.appguard.domain.model.BlockRule
import com.genius.appguard.domain.model.OverlayShape
import com.genius.appguard.domain.model.ShieldColor
import com.genius.appguard.service.overlay.ShieldView
import com.genius.appguard.ui.components.ColorDot
import com.genius.appguard.ui.components.HairlineDivider
import com.genius.appguard.ui.components.OptionChip
import com.genius.appguard.ui.components.PageHeader
import com.genius.appguard.ui.components.PlainField
import com.genius.appguard.ui.components.SectionTitle
import com.genius.appguard.ui.components.ShapeGlyph
import com.genius.appguard.ui.components.SliderRow
import com.genius.appguard.ui.components.SwitchRow
import com.genius.appguard.ui.theme.Palette
import kotlin.math.roundToInt

/**
 * One scrolling page, no tabs and no save button: the draft is handed back on every change
 * and the caller persists it when the user leaves the page.
 */
@Composable
fun RuleEditorScreen(rule: BlockRule, onChange: (BlockRule) -> Unit, onBack: () -> Unit, onDelete: () -> Unit) {
    var draft by remember(rule.id) { mutableStateOf(rule) }
    var confirmDelete by remember(rule.id) { mutableStateOf(false) }
    fun update(r: BlockRule) { draft = r; onChange(r) }
    val style = draft.style

    Column(Modifier.fillMaxSize()) {
        PageHeader(draft.appLabel, onBack)
        Column(Modifier.verticalScroll(rememberScrollState()).padding(horizontal = 22.dp).navigationBarsPadding().padding(bottom = 32.dp)) {
            Preview(draft)
            Spacer(Modifier.height(18.dp))
            PlainField(draft.name, { update(draft.copy(name = it.take(40))) }, "اسم العنصر", textStyle = MaterialTheme.typography.titleMedium)
            SwitchRow("مقفل", draft.enabled, { update(draft.copy(enabled = it)) }, Modifier.padding(top = 6.dp))

            SectionTitle("الشكل")
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                listOf(OverlayShape.CIRCLE to "دائرة", OverlayShape.ROUNDED to "مربع", OverlayShape.CROSS to "X").forEach { (shape, label) ->
                    OptionChip(label, style.shape == shape, { update(draft.copy(style = style.copy(shape = shape))) }, leading = { c -> ShapeGlyph(shape, c, size = 16.dp) })
                }
            }
            Spacer(Modifier.height(16.dp))
            Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                ShieldColor.entries.forEach { c -> ColorDot(Color(c.argb), style.color == c) { update(draft.copy(style = style.copy(color = c))) } }
            }
            Spacer(Modifier.height(10.dp))
            SliderRow("الوضوح", "${(style.opacity * 100).roundToInt()}%", (style.opacity - 0.15f) / 0.85f, { update(draft.copy(style = style.copy(opacity = 0.15f + it * 0.85f))) })
            SliderRow("هامش إضافي", "${style.paddingDp}dp", style.paddingDp / 24f, { update(draft.copy(style = style.copy(paddingDp = (it * 24).roundToInt()))) }, steps = 24)

            SectionTitle("عند المحاولة")
            SwitchRow("إظهار رسالة", style.showMessage, { update(draft.copy(style = style.copy(showMessage = it))) })
            if (style.showMessage) {
                PlainField(style.message, { update(draft.copy(style = style.copy(message = it.take(80)))) }, "هذا الإجراء غير مصرح به", singleLine = false)
            }
            SwitchRow("اهتزاز", style.vibrate, { update(draft.copy(style = style.copy(vibrate = it))) })

            SectionTitle("متقدم")
            SwitchRow("شبكة أمان", draft.undoLeaks, { update(draft.copy(undoLeaks = it)) }, subtitle = "إن وصلت ضغطة للعنصر رغم الطبقة، يضغط «رجوع» فوراً")
            SwitchRow("كل العناصر المتشابهة", draft.matchAll, { update(draft.copy(matchAll = it)) }, subtitle = "لقفل كل صفوف قائمة تحمل نفس المعرّف")
            HairlineDivider(Modifier.padding(vertical = 12.dp))
            Text(
                if (confirmDelete) "اضغط مرة أخرى للحذف" else "حذف",
                style = MaterialTheme.typography.labelLarge, color = Palette.Danger,
                modifier = Modifier.clip(CircleShape).clickable { if (confirmDelete) onDelete() else confirmDelete = true }.padding(12.dp),
            )
        }
    }
}

/** Live preview drawn by the very same View that goes over other apps. Tap it. */
@Composable
private fun Preview(rule: BlockRule) {
    Box(
        Modifier.fillMaxWidth().height(170.dp).clip(RoundedCornerShape(28.dp)).background(Color(0x0AFFFFFF)),
        contentAlignment = Alignment.Center,
    ) {
        Box(Modifier.size(width = 140.dp, height = 52.dp).clip(CircleShape).background(Color(0xFF243029)), contentAlignment = Alignment.Center) {
            Text("زر", style = MaterialTheme.typography.labelLarge, color = Color(0xFF9FD8B4))
        }
        val pad = rule.style.paddingDp.dp
        AndroidView(
            factory = { ShieldView(it) {} },
            update = { it.style = rule.style },
            modifier = Modifier.size(width = 140.dp + pad * 2, height = 52.dp + pad * 2),
        )
    }
}
