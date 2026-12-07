package com.genius.appguard.service

import android.content.Context
import android.graphics.Point
import android.os.Build
import android.view.WindowManager

object ScreenMetrics {
    /** Full physical size of the current display in pixels, including system bars. */
    fun size(context: Context): Pair<Int, Int> {
        val wm = context.getSystemService(Context.WINDOW_SERVICE) as WindowManager
        return if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
            val b = wm.maximumWindowMetrics.bounds
            b.width() to b.height()
        } else {
            val p = Point()
            @Suppress("DEPRECATION")
            wm.defaultDisplay.getRealSize(p)
            p.x to p.y
        }
    }
}
