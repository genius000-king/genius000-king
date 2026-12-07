package com.genius.appguard.domain.geometry

import kotlin.math.max
import kotlin.math.min

/** Framework-free rectangle (left/top inclusive, right/bottom exclusive) so geometry is unit-testable on the JVM. */
data class IntRect(val left: Int, val top: Int, val right: Int, val bottom: Int) {
    val width: Int get() = right - left
    val height: Int get() = bottom - top
    val isEmpty: Boolean get() = width <= 0 || height <= 0
    val area: Long get() = if (isEmpty) 0 else width.toLong() * height.toLong()
    val centerX: Float get() = (left + right) / 2f
    val centerY: Float get() = (top + bottom) / 2f

    fun contains(x: Int, y: Int): Boolean = x in left until right && y in top until bottom
    fun contains(other: IntRect): Boolean =
        other.left >= left && other.top >= top && other.right <= right && other.bottom <= bottom

    fun intersects(other: IntRect): Boolean =
        left < other.right && other.left < right && top < other.bottom && other.top < bottom

    fun intersect(other: IntRect): IntRect? {
        val r = IntRect(max(left, other.left), max(top, other.top), min(right, other.right), min(bottom, other.bottom))
        return if (r.isEmpty) null else r
    }

    fun inset(by: Int): IntRect = IntRect(left - by, top - by, right + by, bottom + by)

    fun offset(dx: Int, dy: Int): IntRect = IntRect(left + dx, top + dy, right + dx, bottom + dy)

    companion object {
        val EMPTY = IntRect(0, 0, 0, 0)
    }
}
