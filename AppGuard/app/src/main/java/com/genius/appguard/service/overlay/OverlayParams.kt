package com.genius.appguard.service.overlay

import android.graphics.PixelFormat
import android.os.Build
import android.view.Gravity
import android.view.WindowManager

/**
 * Window parameters for everything AppGuard draws over other apps.
 *
 * TYPE_ACCESSIBILITY_OVERLAY is the window type reserved for accessibility services:
 * it sits above every app window (and the keyboard), it is trusted for touches and it needs
 * no SYSTEM_ALERT_WINDOW permission — the accessibility grant is the permission.
 */
internal object OverlayParams {

    private const val BASE_FLAGS =
        WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or
            WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL or
            WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN or
            WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS or
            WindowManager.LayoutParams.FLAG_HARDWARE_ACCELERATED

    fun absolute(x: Int, y: Int, width: Int, height: Int, touchable: Boolean = true, title: String) =
        WindowManager.LayoutParams(
            width, height,
            WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY,
            BASE_FLAGS or (if (touchable) 0 else WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE),
            PixelFormat.TRANSLUCENT,
        ).apply {
            // LEFT, not START: coordinates come from getBoundsInScreen(), which is always left-based,
            // even when the phone runs in Arabic/RTL.
            gravity = Gravity.TOP or Gravity.LEFT
            this.x = x
            this.y = y
            setTitle(title)
            applyScreenSpace()
        }

    fun fullScreen(title: String) = WindowManager.LayoutParams(
        WindowManager.LayoutParams.MATCH_PARENT,
        WindowManager.LayoutParams.MATCH_PARENT,
        WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY,
        BASE_FLAGS,
        PixelFormat.TRANSLUCENT,
    ).apply {
        gravity = Gravity.TOP or Gravity.LEFT
        setTitle(title)
        applyScreenSpace()
    }

    /** Make the window use raw screen coordinates: no inset from status/nav bars or display cutouts. */
    private fun WindowManager.LayoutParams.applyScreenSpace() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
            layoutInDisplayCutoutMode = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
                WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_ALWAYS
            } else {
                WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES
            }
        }
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
            fitInsetsTypes = 0
            isFitInsetsIgnoringVisibility = true
        }
    }
}
