package com.genius.appguard.ui.components

import androidx.activity.compose.BackHandler
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.core.spring
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.scaleIn
import androidx.compose.animation.scaleOut
import androidx.compose.animation.slideInVertically
import androidx.compose.animation.slideOutVertically
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Close
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import com.genius.appguard.ui.theme.Palette

private val SheetShape = RoundedCornerShape(36.dp)

/** Dimmed backdrop shared by dialogs and sheets. */
@Composable
private fun Scrim(visible: Boolean, onDismiss: () -> Unit) {
    AnimatedVisibility(visible, enter = fadeIn(tween(250)), exit = fadeOut(tween(200))) {
        Box(
            Modifier
                .fillMaxSize()
                .background(Color(0x99000000))
                .clickable(remember { MutableInteractionSource() }, indication = null, onClick = onDismiss),
        )
    }
}

@Composable
private fun SheetHeader(title: String, subtitle: String?, onClose: () -> Unit) {
    Row(verticalAlignment = Alignment.Top) {
        Column(Modifier.weight(1f).padding(top = 4.dp)) {
            Text(title, style = MaterialTheme.typography.headlineSmall, color = Palette.TextPrimary)
            if (subtitle != null) {
                Spacer(Modifier.height(2.dp))
                Text(subtitle, style = MaterialTheme.typography.bodyMedium, color = Palette.TextSecondary)
            }
        }
        Spacer(Modifier.width(12.dp))
        CircleIconButton(Icons.Filled.Close, "إغلاق", onClose, size = 56.dp)
    }
}

private fun Modifier.sheetSurface() = this
    .clip(SheetShape)
    .background(Brush.verticalGradient(listOf(Color(0xFA1D1D1D), Color(0xFA161616))))
    .border(1.dp, Palette.Hairline, SheetShape)
    .clickable(MutableInteractionSource(), indication = null) {}

/** Centered floating card (the "إعدادات النموذج" look). */
@Composable
fun FloatingDialog(
    visible: Boolean,
    title: String,
    subtitle: String? = null,
    onDismiss: () -> Unit,
    content: @Composable ColumnScope.() -> Unit,
) {
    if (visible) BackHandler(onBack = onDismiss)
    Box(Modifier.fillMaxSize()) {
        Scrim(visible, onDismiss)
        AnimatedVisibility(
            visible,
            modifier = Modifier.align(Alignment.Center),
            enter = fadeIn(tween(220)) + scaleIn(spring(dampingRatio = 0.82f, stiffness = 380f), initialScale = 0.92f),
            exit = fadeOut(tween(160)) + scaleOut(targetScale = 0.96f),
        ) {
            Column(
                Modifier
                    .statusBarsPadding()
                    .navigationBarsPadding()
                    .imePadding()
                    .padding(horizontal = 16.dp, vertical = 20.dp)
                    .fillMaxWidth()
                    .sheetSurface()
                    .padding(22.dp),
            ) {
                SheetHeader(title, subtitle, onDismiss)
                Spacer(Modifier.height(20.dp))
                content()
            }
        }
    }
}

/** Bottom sheet with a grab handle (the "إضافة إلى المحادثة" look). */
@Composable
fun BottomPanel(
    visible: Boolean,
    title: String,
    subtitle: String? = null,
    onDismiss: () -> Unit,
    content: @Composable ColumnScope.() -> Unit,
) {
    if (visible) BackHandler(onBack = onDismiss)
    Box(Modifier.fillMaxSize()) {
        Scrim(visible, onDismiss)
        AnimatedVisibility(
            visible,
            modifier = Modifier.align(Alignment.BottomCenter),
            enter = slideInVertically(spring(dampingRatio = 0.86f, stiffness = 420f)) { it } + fadeIn(),
            exit = slideOutVertically(tween(220)) { it } + fadeOut(tween(220)),
        ) {
            Column(
                Modifier
                    .navigationBarsPadding()
                    .padding(12.dp)
                    .fillMaxWidth()
                    .sheetSurface()
                    .padding(start = 22.dp, end = 22.dp, bottom = 22.dp, top = 12.dp),
            ) {
                Box(Modifier.fillMaxWidth(), contentAlignment = Alignment.Center) {
                    Box(Modifier.width(56.dp).height(5.dp).clip(CircleShape).background(Color(0xFF3A3A3A)))
                }
                Spacer(Modifier.height(16.dp))
                SheetHeader(title, subtitle, onDismiss)
                Spacer(Modifier.height(20.dp))
                content()
            }
        }
    }
}
