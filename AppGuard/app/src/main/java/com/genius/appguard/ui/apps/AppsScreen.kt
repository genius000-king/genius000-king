package com.genius.appguard.ui.apps

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.asPaddingValues
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.navigationBars
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import com.genius.appguard.data.InstalledApp
import com.genius.appguard.ui.components.AppIcon
import com.genius.appguard.ui.components.PageHeader
import com.genius.appguard.ui.components.PlainField
import com.genius.appguard.ui.components.rememberAppIcon
import com.genius.appguard.ui.theme.Palette

/** Choosing an app *is* starting the picker: one tap, no intermediate sheet. */
@Composable
fun AppsScreen(
    apps: List<InstalledApp>?,
    ruleCounts: Map<String, Int>,
    onBack: () -> Unit,
    onAppClick: (InstalledApp) -> Unit,
) {
    var query by rememberSaveable { mutableStateOf("") }
    val filtered = remember(apps, query) {
        val q = query.trim().lowercase()
        apps.orEmpty().filter { q.isEmpty() || it.label.lowercase().contains(q) || it.packageName.contains(q) }
    }
    val bottom = WindowInsets.navigationBars.asPaddingValues().calculateBottomPadding()
    Column(Modifier.fillMaxSize()) {
        PageHeader("اختر تطبيقاً", onBack)
        PlainField(query, { query = it }, "بحث", Modifier.padding(horizontal = 22.dp, vertical = 8.dp))
        Text(
            "سيُفتح التطبيق، انتقل للشاشة المطلوبة ثم اضغط «تحديد».",
            style = MaterialTheme.typography.bodySmall, color = Palette.TextTertiary,
            modifier = Modifier.padding(horizontal = 26.dp, vertical = 6.dp),
        )
        if (apps == null) {
            Box(Modifier.fillMaxWidth().padding(48.dp), contentAlignment = Alignment.Center) {
                CircularProgressIndicator(color = Palette.Ivory, strokeWidth = 2.dp, modifier = Modifier.size(26.dp))
            }
        }
        LazyColumn(contentPadding = PaddingValues(start = 12.dp, end = 12.dp, top = 4.dp, bottom = bottom + 24.dp)) {
            items(filtered, key = { it.packageName }) { app ->
                Row(
                    Modifier.fillMaxWidth().clip(RoundedCornerShape(20.dp)).clickable { onAppClick(app) }.padding(horizontal = 10.dp, vertical = 10.dp).animateItem(),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    AppIcon(rememberAppIcon(app.packageName), 44.dp)
                    Spacer(Modifier.width(16.dp))
                    Text(app.label, style = MaterialTheme.typography.titleSmall, color = Palette.TextPrimary, maxLines = 1, overflow = TextOverflow.Ellipsis, modifier = Modifier.weight(1f))
                    val n = ruleCounts[app.packageName] ?: 0
                    if (n > 0) Text("$n مقفل", style = MaterialTheme.typography.labelMedium, color = Palette.TextSecondary)
                }
            }
        }
    }
}
