package com.genius.appguard.service.overlay

import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.core.spring
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.scaleIn
import androidx.compose.animation.scaleOut
import androidx.compose.animation.slideInVertically
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import com.genius.appguard.ui.theme.Palette

@Composable
internal fun MessagePill(text: String, success: Boolean, visible: Boolean) {
    Box(Modifier.fillMaxWidth().padding(horizontal = 24.dp, vertical = 6.dp), contentAlignment = Alignment.Center) {
        AnimatedVisibility(
            visible = visible,
            enter = fadeIn() + scaleIn(spring(dampingRatio = 0.6f, stiffness = 500f), initialScale = 0.85f) + slideInVertically { it / 3 },
            exit = fadeOut() + scaleOut(targetScale = 0.92f),
        ) {
            Row(
                Modifier
                    .widthIn(max = 420.dp)
                    .shadow(24.dp, CircleShape, ambientColor = Color.Black, spotColor = Color.Black)
                    .clip(CircleShape)
                    .background(Color(0xF0191919))
                    .border(1.dp, Palette.HairlineStrong, CircleShape)
                    .padding(start = 10.dp, end = 22.dp, top = 10.dp, bottom = 10.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                val accent = if (success) Palette.Live else Palette.Danger
                Box(Modifier.size(32.dp).clip(CircleShape).background(accent.copy(alpha = 0.16f)), contentAlignment = Alignment.Center) {
                    Canvas(Modifier.size(16.dp)) {
                        val s = Stroke(width = 2.2.dp.toPx(), cap = StrokeCap.Round)
                        if (success) {
                            drawLine(accent, Offset(size.width * 0.1f, size.height * 0.55f), Offset(size.width * 0.4f, size.height * 0.85f), s.width, StrokeCap.Round)
                            drawLine(accent, Offset(size.width * 0.4f, size.height * 0.85f), Offset(size.width * 0.92f, size.height * 0.18f), s.width, StrokeCap.Round)
                        } else {
                            drawCircle(accent, radius = size.minDimension / 2f, style = s)
                            drawLine(accent, Offset(size.width * 0.18f, size.height * 0.18f), Offset(size.width * 0.82f, size.height * 0.82f), s.width, StrokeCap.Round)
                        }
                    }
                }
                Spacer(Modifier.width(12.dp))
                Text(text, style = MaterialTheme.typography.titleSmall, color = Palette.TextPrimary, maxLines = 2, overflow = TextOverflow.Ellipsis)
            }
        }
    }
}
