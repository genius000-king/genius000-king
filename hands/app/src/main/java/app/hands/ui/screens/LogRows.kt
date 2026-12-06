package app.hands.ui.screens

import android.graphics.BitmapFactory
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.spring
import androidx.compose.animation.core.tween
import androidx.compose.animation.expandVertically
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.shrinkVertically
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.graphics.lerp
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextDirection
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import app.hands.core.log.LogEvent
import app.hands.ui.Formatters
import app.hands.ui.LocalNowOverride
import app.hands.ui.components.HandsIcons
import app.hands.ui.components.pressable
import app.hands.ui.theme.HandsColors
import app.hands.ui.theme.HandsShapes
import app.hands.ui.theme.HandsType
import app.hands.ui.theme.LocalMotionEnabled

fun toolIcon(tool: String): ImageVector = when (tool) {
    "tap", "tap_element", "double_tap", "long_press" -> HandsIcons.Tap
    "swipe", "scroll" -> HandsIcons.Swipe
    "drag" -> HandsIcons.Drag
    "pinch" -> HandsIcons.Pinch
    "type_text" -> HandsIcons.Type
    "press_key" -> HandsIcons.Keyboard
    "screenshot" -> HandsIcons.Camera
    "get_ui_tree", "find_elements" -> HandsIcons.List
    "open_app", "list_apps", "current_app" -> HandsIcons.Apps
    "list_files", "file_info", "move_files", "copy_files", "make_dir", "delete_files" -> HandsIcons.Folder
    "wait" -> HandsIcons.Clock
    "set_clipboard" -> HandsIcons.Clipboard
    "start_recording", "stop_recording" -> HandsIcons.Record
    else -> HandsIcons.Info
}

/**
 * One tool call. [compact] = icon, name, time (home "Live" section); otherwise also summary, duration and a
 * single-line error that expands on tap. New rows slide in from the top and glow briefly (SPEC §7).
 */
@Composable
fun EventRow(e: LogEvent, compact: Boolean, modifier: Modifier = Modifier) {
    val ctx = LocalContext.current
    val motion = LocalMotionEnabled.current
    val nowOverride = LocalNowOverride.current
    val fresh = remember(e.id) { nowOverride == null && System.currentTimeMillis() - e.atMs < 2500 }
    val appear = remember(e.id) { Animatable(if (fresh && motion) 0f else 1f) }
    val glow = remember(e.id) { Animatable(if (fresh) 1f else 0f) }
    LaunchedEffect(e.id) {
        if (fresh && motion) appear.animateTo(1f, spring(0.78f, 360f))
        if (fresh) glow.animateTo(0f, tween(if (motion) 1600 else 0))
    }
    var open by remember(e.id) { mutableStateOf(false) }
    val thumb = remember(e.id) { e.thumbnail?.let { b -> runCatching { BitmapFactory.decodeByteArray(b, 0, b.size)?.asImageBitmap() }.getOrNull() } }
    val expandable = !compact && (thumb != null || (!e.ok && e.error != null))
    val density = androidx.compose.ui.platform.LocalDensity.current.density
    val border = lerp(HandsColors.stroke, HandsColors.success.copy(alpha = 0.55f), glow.value)
    Column(
        modifier
            .fillMaxWidth()
            .graphicsLayer {
                val v = appear.value
                alpha = v.coerceIn(0f, 1f)
                translationY = -(1f - v) * 24f * density
            }
            .clip(HandsShapes.inner)
            .background(lerp(HandsColors.surface, Color(0xFF1F2420), glow.value * 0.6f))
            .border(1.dp, border, HandsShapes.inner)
            .let { if (expandable) it.pressable { open = !open } else it }
            .padding(horizontal = 12.dp, vertical = if (compact) 9.dp else 12.dp),
    ) {
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            Box(
                Modifier.size(if (compact) 32.dp else 38.dp).clip(CircleShape).background(HandsColors.surfaceRaised).border(1.dp, HandsColors.stroke, CircleShape),
                contentAlignment = Alignment.Center,
            ) { Icon(toolIcon(e.tool), null, tint = HandsColors.textPrimary, modifier = Modifier.size(if (compact) 17.dp else 19.dp)) }
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(1.dp)) {
                Text(e.tool, style = HandsType.body.copy(fontWeight = FontWeight.SemiBold, fontSize = 15.sp), maxLines = 1, overflow = TextOverflow.Ellipsis)
                if (!compact && e.summary.isNotEmpty()) Text(
                    e.summary, style = HandsType.mono.copy(color = HandsColors.textSecondary, fontSize = 12.sp, textDirection = TextDirection.Ltr),
                    maxLines = 1, overflow = TextOverflow.Ellipsis,
                )
                if (!compact && !e.ok && e.error != null) Text(
                    e.error, style = HandsType.caption.copy(color = HandsColors.danger),
                    maxLines = if (open) 4 else 1, overflow = TextOverflow.Ellipsis,
                )
            }
            // meta column: fixed width so dot/time/duration line up across rows
            Column(Modifier.width(84.dp), horizontalAlignment = Alignment.End, verticalArrangement = Arrangement.spacedBy(2.dp)) {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    Box(Modifier.size(7.dp).background(if (e.ok) HandsColors.success else HandsColors.danger, CircleShape))
                    AgoText(e.atMs)
                }
                if (!compact) Text(Formatters.duration(ctx, e.durationMs), style = HandsType.caption.copy(color = HandsColors.textTertiary, fontSize = 12.sp), maxLines = 1)
            }
        }
        if (thumb != null && !compact) AnimatedVisibility(
            open,
            enter = expandVertically(spring(0.85f, 380f)) + fadeIn(tween(200)),
            exit = shrinkVertically(tween(200)) + fadeOut(tween(120)),
        ) {
            Image(
                thumb, null, contentScale = ContentScale.Fit,
                modifier = Modifier.padding(top = 12.dp).fillMaxWidth().heightIn(max = 320.dp).clip(RoundedCornerShape(16.dp)).border(1.dp, HandsColors.stroke, RoundedCornerShape(16.dp)),
            )
        }
    }
}

@Composable
private fun AgoText(atMs: Long) {
    val ctx = LocalContext.current
    val now by rememberNowMs()
    Text(Formatters.ago(ctx, now - atMs), style = HandsType.caption.copy(fontSize = 12.sp), maxLines = 1, softWrap = false)
}
