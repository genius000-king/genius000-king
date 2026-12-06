package app.hands.ui.theme

import androidx.compose.foundation.text.selection.LocalTextSelectionColors
import androidx.compose.foundation.text.selection.TextSelectionColors
import androidx.compose.material3.ColorScheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.ui.graphics.Color

private val scheme: ColorScheme = darkColorScheme(
    primary = HandsColors.pill,
    onPrimary = HandsColors.onPill,
    background = HandsColors.bg,
    onBackground = HandsColors.textPrimary,
    surface = HandsColors.surfaceSolid,
    onSurface = HandsColors.textPrimary,
    surfaceVariant = HandsColors.surfaceRaised,
    onSurfaceVariant = HandsColors.textSecondary,
    outline = HandsColors.strokeStrong,
    error = HandsColors.danger,
)

@Composable
fun HandsTheme(content: @Composable () -> Unit) {
    MaterialTheme(colorScheme = scheme) {
        ProvideMotion {
            CompositionLocalProvider(
                LocalTextSelectionColors provides TextSelectionColors(HandsColors.pill, Color.White.copy(alpha = 0.25f)),
                content = content,
            )
        }
    }
}
