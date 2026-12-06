package app.hands.ui.theme

import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.Font
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.sp
import app.hands.R

val PlexFamily = FontFamily(
    Font(R.font.plex_regular, FontWeight.Normal),
    Font(R.font.plex_medium, FontWeight.Medium),
    Font(R.font.plex_semibold, FontWeight.SemiBold),
    Font(R.font.plex_bold, FontWeight.Bold),
)

/** Scale from SPEC §7: display 34/700, title 26/700, headline 20/600, body 16/400, label 14/500, caption 13/400. */
object HandsType {
    val display = TextStyle(fontFamily = PlexFamily, fontWeight = FontWeight.Bold, fontSize = 34.sp, lineHeight = 42.sp, color = HandsColors.textPrimary)
    val title = TextStyle(fontFamily = PlexFamily, fontWeight = FontWeight.Bold, fontSize = 26.sp, lineHeight = 34.sp, color = HandsColors.textPrimary)
    val headline = TextStyle(fontFamily = PlexFamily, fontWeight = FontWeight.SemiBold, fontSize = 20.sp, lineHeight = 28.sp, color = HandsColors.textPrimary)
    val body = TextStyle(fontFamily = PlexFamily, fontWeight = FontWeight.Normal, fontSize = 16.sp, lineHeight = 24.sp, color = HandsColors.textPrimary)
    val label = TextStyle(fontFamily = PlexFamily, fontWeight = FontWeight.Medium, fontSize = 14.sp, lineHeight = 20.sp, color = HandsColors.textSecondary)
    val caption = TextStyle(fontFamily = PlexFamily, fontWeight = FontWeight.Normal, fontSize = 13.sp, lineHeight = 19.sp, color = HandsColors.textSecondary)
    val mono = TextStyle(fontFamily = FontFamily.Monospace, fontWeight = FontWeight.Normal, fontSize = 13.sp, lineHeight = 19.sp, color = HandsColors.textPrimary)
}
