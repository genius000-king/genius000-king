package com.genius.appguard.domain.geometry

/**
 * Turns the visible area of an element into the final rectangle of the shield window.
 *
 * The shield grows by [paddingPx] on each side but never leaves [bounds] (the app window)
 * so it cannot spill over the status bar, the navigation bar or a neighbouring split-screen app.
 * It also never shrinks below the element itself: the whole element must stay untouchable.
 */
object ShieldGeometry {
    fun shieldRect(visible: IntRect, paddingPx: Int, bounds: IntRect?): IntRect {
        val grown = visible.inset(paddingPx.coerceAtLeast(0))
        val clipped = if (bounds != null) grown.intersect(bounds) ?: visible else grown
        // Clipping to the window must never lose part of the element itself.
        return IntRect(
            minOf(clipped.left, visible.left),
            minOf(clipped.top, visible.top),
            maxOf(clipped.right, visible.right),
            maxOf(clipped.bottom, visible.bottom),
        )
    }
}
