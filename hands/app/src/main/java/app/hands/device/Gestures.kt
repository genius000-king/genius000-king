package app.hands.device

import android.accessibilityservice.AccessibilityService
import android.accessibilityservice.GestureDescription
import android.graphics.Path
import android.graphics.PointF
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.suspendCancellableCoroutine
import kotlinx.coroutines.withContext
import kotlin.coroutines.resume

/** Localised chip labels shown next to touch indicators. */
class GestureLabels(
    val tap: String = "tap",
    val doubleTap: String = "double tap",
    val longPress: String = "long press",
    val swipe: String = "swipe",
    val drag: String = "drag",
    val pinch: String = "pinch",
    val type: String = "type",
)

/**
 * Real touch gestures via dispatchGesture (SPEC §2.2). All coordinates here are DEVICE pixels;
 * callers convert from image space with [CoordMapper]. Each call suspends until the system
 * reports completion; a cancelled gesture raises [DeviceException].
 */
class Gestures(
    private val service: AccessibilityService,
    private val overlay: TouchOverlay,
    private val indicators: () -> Boolean,
    private val labels: GestureLabels,
) {
    private fun p(x: Float, y: Float) = Path().apply { moveTo(x, y); lineTo(x + 1f, y) }

    private fun line(x1: Float, y1: Float, x2: Float, y2: Float) = Path().apply { moveTo(x1, y1); lineTo(x2, y2) }

    private suspend fun dispatch(g: GestureDescription) {
        val ok = withContext(Dispatchers.Main.immediate) {
            suspendCancellableCoroutine { cont ->
                val cb = object : AccessibilityService.GestureResultCallback() {
                    override fun onCompleted(d: GestureDescription?) { if (cont.isActive) cont.resume(true) }
                    override fun onCancelled(d: GestureDescription?) { if (cont.isActive) cont.resume(false) }
                }
                val accepted = try { service.dispatchGesture(g, cb, null) } catch (_: Throwable) { false }
                if (!accepted && cont.isActive) cont.resume(false)
            }
        }
        if (!ok) throw DeviceException("gesture was cancelled by the system")
    }

    suspend fun tap(x: Float, y: Float) {
        if (indicators()) overlay.tap(x, y, labels.tap)
        dispatch(GestureDescription.Builder().addStroke(GestureDescription.StrokeDescription(p(x, y), 0, 60)).build())
    }

    suspend fun doubleTap(x: Float, y: Float) {
        if (indicators()) overlay.doubleTap(x, y, labels.doubleTap)
        val b = GestureDescription.Builder()
        b.addStroke(GestureDescription.StrokeDescription(p(x, y), 0, 60))
        b.addStroke(GestureDescription.StrokeDescription(p(x, y), 150, 60))
        dispatch(b.build())
    }

    suspend fun longPress(x: Float, y: Float, durationMs: Long) {
        val d = durationMs.coerceIn(100, 10_000)
        if (indicators()) overlay.longPress(x, y, d, labels.longPress)
        dispatch(GestureDescription.Builder().addStroke(GestureDescription.StrokeDescription(p(x, y), 0, d)).build())
    }

    suspend fun swipe(x1: Float, y1: Float, x2: Float, y2: Float, durationMs: Long) {
        val d = durationMs.coerceIn(50, 10_000)
        if (indicators()) overlay.trail(listOf(PointF(x1, y1), PointF(x2, y2)), 0, d, labels.swipe)
        dispatch(GestureDescription.Builder().addStroke(GestureDescription.StrokeDescription(line(x1, y1, x2, y2), 0, d)).build())
    }

    /** Hold 400 ms at the start (picks the item up), then move: for drag & drop and re-ordering icons. */
    suspend fun drag(x1: Float, y1: Float, x2: Float, y2: Float, durationMs: Long) {
        val d = durationMs.coerceIn(100, 10_000)
        val hold = 400L
        if (indicators()) {
            overlay.longPress(x1, y1, hold, labels.drag)
            overlay.trail(listOf(PointF(x1, y1), PointF(x2, y2)), hold, d, null)
        }
        val first = GestureDescription.StrokeDescription(p(x1, y1), 0, hold, true)
        val second = first.continueStroke(line(x1, y1, x2, y2), hold, d, false)
        dispatch(GestureDescription.Builder().addStroke(first).addStroke(second).build())
    }

    /** Two fingers moving symmetrically around (cx, cy); [radiusFar]/[radiusNear] are device px. */
    suspend fun pinch(cx: Float, cy: Float, zoomIn: Boolean, radiusFar: Float, radiusNear: Float, durationMs: Long, maxX: Float, maxY: Float) {
        val (r0, r1) = if (zoomIn) radiusNear to radiusFar else radiusFar to radiusNear
        fun cl(v: Float, m: Float) = v.coerceIn(0f, m)
        val a0 = PointF(cl(cx - r0, maxX), cy); val a1 = PointF(cl(cx - r1, maxX), cy)
        val b0 = PointF(cl(cx + r0, maxX), cy); val b1 = PointF(cl(cx + r1, maxX), cy)
        val d = durationMs.coerceIn(100, 5_000)
        if (indicators()) overlay.pinch(listOf(a0, a1), listOf(b0, b1), d, labels.pinch)
        val g = GestureDescription.Builder()
            .addStroke(GestureDescription.StrokeDescription(line(a0.x, a0.y, a1.x, a1.y), 0, d))
            .addStroke(GestureDescription.StrokeDescription(line(b0.x, b0.y, b1.x, b1.y), 0, d))
            .build()
        dispatch(g)
    }

    /** Polyline through up to 20 device-px points. */
    suspend fun path(points: List<PointF>, durationMs: Long) {
        require(points.size in 2..20) { "path needs 2..20 points" }
        val d = durationMs.coerceIn(50, 20_000)
        if (indicators()) overlay.trail(points, 0, d, labels.swipe)
        val path = Path().apply { moveTo(points[0].x, points[0].y); for (i in 1 until points.size) lineTo(points[i].x, points[i].y) }
        dispatch(GestureDescription.Builder().addStroke(GestureDescription.StrokeDescription(path, 0, d)).build())
    }

    /**
     * Dispatches planned gestures (device px) one after another. Each stroke is one continuous Path through
     * all its points. Comet trails are shown for at most [MAX_TRAILS] strokes per call to keep the overlay cheap.
     */
    suspend fun drawGestures(gestures: List<PlannedGesture>) {
        var trails = 0
        for (g in gestures) {
            val b = GestureDescription.Builder()
            for (s in g.strokes) {
                val pts = s.points
                val path = Path().apply {
                    moveTo(pts[0].x.toFloat(), pts[0].y.toFloat())
                    if (pts.size == 1) lineTo(pts[0].x.toFloat() + 1f, pts[0].y.toFloat())
                    for (i in 1 until pts.size) lineTo(pts[i].x.toFloat(), pts[i].y.toFloat())
                }
                b.addStroke(GestureDescription.StrokeDescription(path, s.startMs, s.durationMs))
                if (indicators() && pts.size >= 2 && trails < MAX_TRAILS) {
                    trails++
                    overlay.trail(pts.map { PointF(it.x.toFloat(), it.y.toFloat()) }, s.startMs, s.durationMs, null)
                }
            }
            dispatch(b.build())
        }
    }

    fun typeIndicator(x: Float, y: Float) { if (indicators()) overlay.label(x, y, labels.type) }

    private companion object { const val MAX_TRAILS = 60 }
}
