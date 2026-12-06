package app.hands.ui

import android.content.Context
import app.hands.R
import java.util.Locale

/** All numbers are formatted with Latin digits in every locale (matches the reference app). */
object Formatters {
    fun ago(ctx: Context, deltaMs: Long): String {
        val s = (deltaMs / 1000).coerceAtLeast(0)
        return when {
            s < 3 -> ctx.getString(R.string.time_now)
            s < 60 -> ctx.getString(R.string.time_s, s.toString())
            s < 120 -> ctx.getString(R.string.time_m_one)
            s < 3600 -> ctx.getString(R.string.time_m, (s / 60).toString())
            else -> ctx.getString(R.string.time_h, (s / 3600).toString())
        }
    }

    /** "0.6", "1.2": always seconds with one decimal. */
    fun seconds(ms: Long): String = String.format(Locale.US, "%.1f", ms.coerceAtLeast(0) / 1000.0)

    fun duration(ctx: Context, ms: Long): String = ctx.getString(R.string.dur_s, seconds(ms))

    /** 00:07 / 12:34 / 1:02:03 */
    fun uptime(ms: Long): String {
        val t = (ms / 1000).coerceAtLeast(0)
        val h = t / 3600; val m = (t % 3600) / 60; val s = t % 60
        return if (h > 0) String.format(Locale.US, "%d:%02d:%02d", h, m, s) else String.format(Locale.US, "%02d:%02d", m, s)
    }
}
