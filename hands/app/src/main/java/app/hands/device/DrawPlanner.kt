package app.hands.device

data class Pt(val x: Double, val y: Double)

/** One continuous finger stroke inside a gesture: [startMs] is relative to the gesture start. */
data class PlannedStroke(val points: List<Pt>, val startMs: Long, val durationMs: Long)

/** A batch of strokes dispatched with ONE dispatchGesture call. */
data class PlannedGesture(val strokes: List<PlannedStroke>) {
    val totalMs: Long get() = strokes.maxOf { it.startMs + it.durationMs }
}

/**
 * Pure planning for the `draw` / `path` tools: validates caps, splits strokes that would exceed the
 * system's maximum gesture duration, and packs consecutive strokes into as few gestures as the system
 * allows (max strokes per gesture, max total duration). Strokes inside a gesture run one after another
 * with a tiny gap, so the finger lifts between them.
 */
object DrawPlanner {
    const val MAX_STROKES = 200
    const val MAX_POINTS = 2000
    const val GAP_MS = 12L
    const val MIN_STROKE_MS = 10L

    /** Throws [IllegalArgumentException] with a model-readable message when the caps are exceeded. */
    fun validate(strokes: List<List<Pt>>) {
        require(strokes.isNotEmpty()) { "strokes must contain at least one stroke" }
        require(strokes.size <= MAX_STROKES) { "Too many strokes (${strokes.size}); the limit is $MAX_STROKES per call" }
        require(strokes.none { it.isEmpty() }) { "every stroke needs at least one point" }
        val points = strokes.sumOf { it.size }
        require(points <= MAX_POINTS) { "Too many points ($points); the limit is $MAX_POINTS per call" }
    }

    fun plan(strokes: List<List<Pt>>, durationMsPerStroke: Long, maxGestureMs: Long, maxStrokesPerGesture: Int): List<PlannedGesture> {
        validate(strokes)
        val perGesture = maxStrokesPerGesture.coerceAtLeast(1)

        val flat = ArrayList<Pair<List<Pt>, Long>>()
        for (s in strokes) flat += split(s, durationMsPerStroke.coerceAtLeast(MIN_STROKE_MS), maxGestureMs)

        val out = ArrayList<PlannedGesture>()
        var cur = ArrayList<PlannedStroke>()
        var t = 0L
        for ((pts, d) in flat) {
            val start = if (cur.isEmpty()) 0L else t + GAP_MS
            if (cur.isNotEmpty() && (cur.size >= perGesture || start + d > maxGestureMs)) {
                out += PlannedGesture(cur); cur = ArrayList()
            }
            val s = if (cur.isEmpty()) 0L else start
            cur += PlannedStroke(pts, s, d)
            t = s + d
        }
        if (cur.isNotEmpty()) out += PlannedGesture(cur)
        return out
    }

    /** Splits one stroke longer than [maxMs] into chunks that share their end/start point. */
    private fun split(pts: List<Pt>, durationMs: Long, maxMs: Long): List<Pair<List<Pt>, Long>> {
        if (durationMs <= maxMs || pts.size < 3) return listOf(pts to durationMs.coerceAtMost(maxMs))
        val chunks = ((durationMs + maxMs - 1) / maxMs).toInt().coerceAtMost(pts.size - 1)
        val segs = pts.size - 1
        val res = ArrayList<Pair<List<Pt>, Long>>()
        var from = 0
        var spent = 0L
        for (c in 1..chunks) {
            val to = if (c == chunks) segs else (segs * c) / chunks
            if (to <= from) continue
            val d = if (c == chunks) durationMs - spent else durationMs * c / chunks - spent
            res += pts.subList(from, to + 1) to d.coerceAtLeast(MIN_STROKE_MS)
            spent += d
            from = to
        }
        return res
    }
}
