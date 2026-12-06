package app.hands.device

import kotlin.math.max
import kotlin.math.min
import kotlin.math.roundToInt

/**
 * The ONE coordinate space exposed to the model is screenshot image space (SPEC §2.1).
 * Real screen = W x H px, scale = min(1, maxSide / max(W, H)), image = round(W*scale) x round(H*scale).
 */
class CoordMapper(val screenW: Int, val screenH: Int, maxSide: Int = DEFAULT_MAX_SIDE) {
    init {
        require(screenW > 0 && screenH > 0) { "screen size must be positive" }
    }

    val scale: Double = min(1.0, maxSide.toDouble() / max(screenW, screenH))
    val imageW: Int = (screenW * scale).roundToInt().coerceAtLeast(1)
    val imageH: Int = (screenH * scale).roundToInt().coerceAtLeast(1)

    /** Image-space coordinate -> device px, clamped inside the screen. */
    fun toDeviceX(x: Double): Float = (x / scale).coerceIn(0.0, (screenW - 1).toDouble()).toFloat()
    fun toDeviceY(y: Double): Float = (y / scale).coerceIn(0.0, (screenH - 1).toDouble()).toFloat()

    /** Device px -> image space. */
    fun toImageX(x: Float): Int = (x * scale).roundToInt()
    fun toImageY(y: Float): Int = (y * scale).roundToInt()

    /** Device distance (px) -> image distance. */
    fun toDeviceLen(d: Double): Float = (d / scale).toFloat()

    val description: String
        get() = "Coordinate space: ${imageW}x${imageH} (matches screenshot). Origin top-left."

    companion object {
        const val DEFAULT_MAX_SIDE = 1600
    }
}
