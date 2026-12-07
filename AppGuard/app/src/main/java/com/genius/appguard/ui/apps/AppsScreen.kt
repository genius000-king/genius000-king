package com.genius.appguard.ui.apps

import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.fadeIn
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
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Search
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Icon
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
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import com.genius.appguard.data.InstalledApp
import com.genius.appguard.ui.components.AppIcon
import com.genius.appguard.ui.components.rememberAppIcon
import com.genius.appguard.ui.theme.Palette

@Composable
fun AppsScreen(
    apps: List<InstalledApp>?,
    ruleCounts: Map<String, Int>,
    contentPadding: PaddingValues,
    onAppClick: (InstalledApp) -> Unit,
) {
    var query by rememberSaveable { mutableStateOf("") }
    val filtered = remember(apps, query) {
        val q = query.trim().lowercase()
        apps.orEmpty().filter { q.isEmpty() || it.label.lowercase().contains(q) || it.packageName.contains(q) }
            .sortedByDescending { (ruleCounts[it.packageName] ?: 0) > 0 }
    }
    LazyColumn(contentPadding = contentPadding, verticalArrangement = Arrangement.spacedBy(10.dp)) {
        item(key = "search") { SearchField(query, { query = it }) }
        item(key = "hint") {
            Text(
                "اختر التطبيق الذي يحتوي العنصر المراد حظره.",
                style = MaterialTheme.typography.bodySmall, color = Palette.TextTertiary, modifier = Modifier.padding(horizontal = 8.dp, vertical = 4.dp),
            )
        }
        if (apps == null) {
            item(key = "loading") {
                Box(Modifier.fillMaxWidth().padding(40.dp), contentAlignment = Alignment.Center) {
                    CircularProgressIndicator(color = Palette.Ivory, strokeWidth = 2.dp, modifier = Modifier.size(28.dp))
                }
            }
        }
        items(filtered, key = { it.packageName }) { app ->
            AppRow(app, ruleCounts[app.packageName] ?: 0, { onAppClick(app) }, Modifier.animateItem())
        }
    }
}

@Composable
private fun SearchField(value: String, onChange: (String) -> Unit) {
    Row(
        Modifier.fillMaxWidth().height(64.dp).clip(CircleShape).border(1.dp, Palette.Hairline, CircleShape).padding(horizontal = 24.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Icon(Icons.Filled.Search, null, tint = Palette.TextSecondary, modifier = Modifier.size(24.dp))
        Spacer(Modifier.width(14.dp))
        Box(Modifier.weight(1f)) {
            if (value.isEmpty()) Text("البحث في التطبيقات", style = MaterialTheme.typography.bodyLarge, color = Palette.TextTertiary)
            BasicTextField(
                value, onChange, singleLine = true,
                textStyle = MaterialTheme.typography.bodyLarge.copy(color = Palette.TextPrimary),
                cursorBrush = SolidColor(Palette.Ivory), modifier = Modifier.fillMaxWidth(),
            )
        }
    }
}

@Composable
private fun AppRow(app: InstalledApp, rules: Int, onClick: () -> Unit, modifier: Modifier) {
    val shape = RoundedCornerShape(24.dp)
    Row(
        modifier
            .fillMaxWidth()
            .clip(shape)
            .clickable(onClick = onClick)
            .padding(horizontal = 12.dp, vertical = 10.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        AppIcon(rememberAppIcon(app.packageName), 48.dp)
        Spacer(Modifier.width(16.dp))
        Column(Modifier.weight(1f)) {
            Text(app.label, style = MaterialTheme.typography.titleMedium, color = Palette.TextPrimary, maxLines = 1, overflow = TextOverflow.Ellipsis)
            Text(app.packageName, style = MaterialTheme.typography.bodySmall, color = Palette.TextTertiary, maxLines = 1, overflow = TextOverflow.Ellipsis)
        }
        AnimatedVisibility(rules > 0, enter = fadeIn()) {
            Box(
                Modifier.clip(CircleShape).background(Palette.Ivory.copy(alpha = 0.1f)).border(1.dp, Palette.Hairline, CircleShape)
                    .padding(horizontal = 12.dp, vertical = 4.dp),
            ) { Text("$rules قاعدة", style = MaterialTheme.typography.labelMedium, color = Palette.TextPrimary) }
        }
    }
}
