package com.genius.appguard.domain.geometry

/**
 * Works out which part of an element is really visible on screen.
 *
 * An element is clipped by the window it lives in, then every window that sits *above* it
 * (keyboard, notification shade, a dialog from another app, picture-in-picture…) removes a piece.
 * We must never put a shield over somebody else's window — that would block the keyboard,
 * for example — so occluded parts are cut away.
 *
 * Because overlay windows are rectangles, the result is the single largest rectangle that
 * survives all occluders.
 */
object VisibleArea {

    fun compute(element: IntRect, container: IntRect?, occluders: List<IntRect>): IntRect? {
        var current: IntRect = (if (container != null) element.intersect(container) else element) ?: return null
        if (current.isEmpty) return null
        for (occluder in occluders) {
            current = subtract(current, occluder) ?: return null
        }
        return current
    }

    /** Largest axis-aligned rectangle of [rect] that does not overlap [hole]. */
    fun subtract(rect: IntRect, hole: IntRect): IntRect? {
        val overlap = rect.intersect(hole) ?: return rect
        if (overlap == rect) return null
        val candidates = listOf(
            IntRect(rect.left, rect.top, rect.right, overlap.top),      // slab above the hole
            IntRect(rect.left, overlap.bottom, rect.right, rect.bottom), // slab below
            IntRect(rect.left, rect.top, overlap.left, rect.bottom),     // slab on the left
            IntRect(overlap.right, rect.top, rect.right, rect.bottom),   // slab on the right
        )
        return candidates.filterNot { it.isEmpty }.maxByOrNull { it.area }
    }
}
