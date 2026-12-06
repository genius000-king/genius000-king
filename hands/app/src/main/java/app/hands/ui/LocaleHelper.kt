package app.hands.ui

import android.content.Context
import android.content.res.Configuration
import java.util.Locale

/** In-app language override (System / Arabic / English) applied in attachBaseContext. */
object LocaleHelper {
    const val PREFS = "hands_ui"
    const val KEY = "language"

    fun save(ctx: Context, lang: String) = ctx.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit().putString(KEY, lang).apply()

    fun wrap(base: Context): Context {
        val lang = base.getSharedPreferences(PREFS, Context.MODE_PRIVATE).getString(KEY, "system") ?: "system"
        if (lang == "system") return base
        val locale = Locale.forLanguageTag(lang)
        Locale.setDefault(locale)
        val cfg = Configuration(base.resources.configuration)
        cfg.setLocale(locale)
        cfg.setLayoutDirection(locale)
        return base.createConfigurationContext(cfg)
    }
}
