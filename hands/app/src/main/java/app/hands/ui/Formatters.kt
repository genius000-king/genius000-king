package app.hands.ui

import android.content.Context
import app.hands.R

object Formatters {
    fun ago(ctx: Context, deltaMs: Long): String {
        val s = (deltaMs / 1000).coerceAtLeast(0)
        return when {
            s < 3 -> ctx.getString(R.string.time_now)
            s < 60 -> ctx.getString(R.string.time_s, s.toInt())
            s < 3600 -> ctx.getString(R.string.time_m, (s / 60).toInt())
            else -> ctx.getString(R.string.time_h, (s / 3600).toInt())
        }
    }

    fun duration(ctx: Context, ms: Long): String =
        if (ms < 1000) ctx.getString(R.string.dur_ms, ms.toInt()) else ctx.getString(R.string.dur_s, ms / 1000.0)

    /** 00:07 / 12:34 / 1:02:03 */
    fun uptime(ms: Long): String {
        val t = (ms / 1000).coerceAtLeast(0)
        val h = t / 3600; val m = (t % 3600) / 60; val s = t % 60
        return if (h > 0) String.format("%d:%02d:%02d", h, m, s) else String.format("%02d:%02d", m, s)
    }
}
