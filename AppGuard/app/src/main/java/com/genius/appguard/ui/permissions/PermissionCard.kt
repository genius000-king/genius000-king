package com.genius.appguard.ui.permissions

import android.content.ActivityNotFoundException
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.provider.Settings
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import com.genius.appguard.ui.components.GhostPillButton
import com.genius.appguard.ui.components.GlassCard
import com.genius.appguard.ui.components.LiveDot
import com.genius.appguard.ui.components.PrimaryPillButton
import com.genius.appguard.ui.components.ShieldMark
import com.genius.appguard.ui.theme.Palette

object SystemScreens {
    fun openAccessibilitySettings(context: Context) = launch(context, Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS))

    /** App info page — where Android 13+ hides "Allow restricted settings" for side-loaded apps. */
    fun openAppInfo(context: Context) = launch(
        context,
        Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:${context.packageName}")),
    )

    private fun launch(context: Context, intent: Intent) {
        try {
            context.startActivity(intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
        } catch (_: ActivityNotFoundException) {
            context.startActivity(Intent(Settings.ACTION_SETTINGS).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
        }
    }
}

/**
 * Prominent disclosure + one-tap path to the accessibility toggle.
 * Says plainly what the service reads, what it does with it and what it never does.
 */
@Composable
fun PermissionCard(enabledButNotRunning: Boolean, modifier: Modifier = Modifier) {
    val context = LocalContext.current
    GlassCard(modifier.fillMaxWidth()) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            ShieldMark(size = 30.dp)
            Spacer(Modifier.width(14.dp))
            Column(Modifier.weight(1f)) {
                Text("فعّل خدمة الحماية", style = MaterialTheme.typography.titleLarge, color = Palette.TextPrimary)
                Row(verticalAlignment = Alignment.CenterVertically) {
                    LiveDot(if (enabledButNotRunning) Palette.Amber else Palette.Danger, 7.dp)
                    Spacer(Modifier.width(6.dp))
                    Text(
                        if (enabledButNotRunning) "مفعّلة لكنها لم تبدأ بعد" else "الخدمة متوقفة",
                        style = MaterialTheme.typography.bodySmall, color = Palette.TextSecondary,
                    )
                }
            }
        }
        Spacer(Modifier.height(16.dp))
        Text(
            "يحتاج AppGuard إلى خدمة «إمكانية الوصول» ليعرف متى يفتح التطبيق المستهدف وأين يقع العنصر المحظور على الشاشة، ثم يضع فوقه طبقة تمنع الضغط.",
            style = MaterialTheme.typography.bodyMedium, color = Palette.TextSecondary,
        )
        Spacer(Modifier.height(12.dp))
        Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Bullet("يقرأ بنية الشاشة للتطبيقات التي تحددها فقط.")
            Bullet("لا يرسل أي بيانات خارج الجهاز، ولا يحتاج إنترنت.")
            Bullet("لا يضغط ولا يكتب نيابة عنك أبداً.")
        }
        Spacer(Modifier.height(20.dp))
        PrimaryPillButton("أوافق — افتح الإعدادات", { SystemScreens.openAccessibilitySettings(context) }, Modifier.fillMaxWidth())
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            Spacer(Modifier.height(14.dp))
            Text(
                "إذا ظهر «إعداد مقيّد» وكان الخيار رمادياً: افتح «معلومات التطبيق»، ثم قائمة النقاط الثلاث، واختر «السماح بالإعدادات المقيدة»، ثم ارجع وفعّل الخدمة.",
                style = MaterialTheme.typography.bodySmall, color = Palette.TextTertiary,
            )
            Spacer(Modifier.height(10.dp))
            GhostPillButton("معلومات التطبيق", { SystemScreens.openAppInfo(context) }, Modifier.fillMaxWidth())
        }
    }
}

@Composable
private fun Bullet(text: String) {
    Row(verticalAlignment = Alignment.Top) {
        Text("•", style = MaterialTheme.typography.bodyMedium, color = Palette.TextTertiary, modifier = Modifier.padding(top = 1.dp))
        Spacer(Modifier.width(8.dp))
        Text(text, style = MaterialTheme.typography.bodyMedium, color = Palette.TextPrimary)
    }
}
