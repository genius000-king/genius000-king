package com.genius.appguard.ui.theme

import androidx.compose.foundation.text.selection.LocalTextSelectionColors
import androidx.compose.foundation.text.selection.TextSelectionColors
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Typography
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.Font
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.sp
import com.genius.appguard.R

/**
 * Visual language: a near-black canvas lit by soft, out-of-focus light; translucent cards
 * with hairline borders and generous radii; warm ivory as the only "loud" colour.
 */
object Palette {
    val Canvas = Color(0xFF111111)
    val CanvasDeep = Color(0xFF0B0B0B)
    val Card = Color(0xFF1A1A1A)
    val CardTranslucent = Color(0xE61A1A1A)
    val Tile = Color(0xFF151515)
    val Hairline = Color(0x1AFFFFFF)
    val HairlineStrong = Color(0x2EFFFFFF)
    val Ivory = Color(0xFFF1EFE9)
    val OnIvory = Color(0xFF121212)
    val TextPrimary = Color(0xFFF2F0EB)
    val TextSecondary = Color(0xFF9C9A96)
    val TextTertiary = Color(0xFF6B6966)
    val Live = Color(0xFF3DDC84)
    val Danger = Color(0xFFFF5A5F)
    val Amber = Color(0xFFFFB547)
    val Glow = Color(0xFFFFFFFF)
}

val PlexArabic = FontFamily(
    Font(R.font.plex_regular, FontWeight.Normal),
    Font(R.font.plex_medium, FontWeight.Medium),
    Font(R.font.plex_semibold, FontWeight.SemiBold),
    Font(R.font.plex_bold, FontWeight.Bold),
)

private fun style(size: Int, weight: FontWeight, line: Int = (size * 1.45f).toInt(), color: Color = Color.Unspecified) =
    TextStyle(fontFamily = PlexArabic, fontSize = size.sp, fontWeight = weight, lineHeight = line.sp, color = color)

private val AppTypography = Typography(
    displaySmall = style(32, FontWeight.Bold, 40),
    headlineMedium = style(28, FontWeight.Bold, 36),
    headlineSmall = style(24, FontWeight.Bold, 32),
    titleLarge = style(20, FontWeight.SemiBold, 28),
    titleMedium = style(17, FontWeight.SemiBold, 24),
    titleSmall = style(15, FontWeight.Medium, 22),
    bodyLarge = style(16, FontWeight.Normal, 26),
    bodyMedium = style(14, FontWeight.Normal, 23),
    bodySmall = style(13, FontWeight.Normal, 21),
    labelLarge = style(15, FontWeight.SemiBold, 20),
    labelMedium = style(13, FontWeight.Medium, 18),
    labelSmall = style(11, FontWeight.Medium, 16),
)

private val Scheme = darkColorScheme(
    primary = Palette.Ivory,
    onPrimary = Palette.OnIvory,
    secondary = Palette.TextSecondary,
    background = Palette.Canvas,
    onBackground = Palette.TextPrimary,
    surface = Palette.Card,
    onSurface = Palette.TextPrimary,
    surfaceVariant = Palette.Tile,
    onSurfaceVariant = Palette.TextSecondary,
    outline = Palette.Hairline,
    outlineVariant = Palette.Hairline,
    error = Palette.Danger,
    surfaceContainerHigh = Palette.Card,
    surfaceContainer = Palette.Card,
)

@Composable
fun AppGuardTheme(content: @Composable () -> Unit) {
    MaterialTheme(colorScheme = Scheme, typography = AppTypography) {
        CompositionLocalProvider(
            // The product is Arabic-first: keep RTL even when the phone itself is in English.
            LocalLayoutDirection provides LayoutDirection.Rtl,
            LocalTextSelectionColors provides TextSelectionColors(Palette.Ivory, Palette.Ivory.copy(alpha = 0.3f)),
            content = content,
        )
    }
}
