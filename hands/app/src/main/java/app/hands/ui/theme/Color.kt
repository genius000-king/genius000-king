package app.hands.ui.theme

import androidx.compose.ui.graphics.Color

/** Design tokens from SPEC §7 ("dark glass"). */
object HandsColors {
    val bg = Color(0xFF0D0D0E)
    val bgGlow = Color(0xFF1C1C1E)
    val surface = Color(0xFF161617).copy(alpha = 0.92f)
    val surfaceSolid = Color(0xFF161617)
    val surfaceRaised = Color(0xFF1E1E20)
    val stroke = Color.White.copy(alpha = 0.08f)
    val strokeStrong = Color.White.copy(alpha = 0.14f)
    val textPrimary = Color(0xFFF2F1EE)
    val textSecondary = Color(0xFF8E8E93)
    val textTertiary = Color(0xFF5C5C61)
    val pill = Color(0xFFEFEDE7)
    val onPill = Color(0xFF111111)
    val success = Color(0xFF34D27B)
    val warning = Color(0xFFF5B14C)
    val danger = Color(0xFFFF5D5D)
    val glowCool = Color(0xFF6C8CFF).copy(alpha = 0.18f)
    val toggleThumbOff = Color(0xFFBDBDBD)
}
