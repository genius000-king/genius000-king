package app.hands.device

import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.PixelFormat
import android.graphics.PointF
import android.graphics.RadialGradient
import android.graphics.RectF
import android.graphics.Shader
import android.graphics.Typeface
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import android.view.View
import android.view.WindowManager
import android.view.animation.DecelerateInterpolator
import android.view.animation.OvershootInterpolator
import app.hands.R
import kotlin.math.hypot
import kotlin.math.max
import kotlin.math.min

/**
 * Full-screen, non-touchable accessibility overlay that draws the "I touched here" indicators
 * (SPEC §2.7). Pure Canvas + frame-synchronised invalidation; no allocations in the draw loop
 * beyond a few short-lived temporaries. All public methods are safe to call from any thread.
 */
class TouchOverlay(private val context: Context) {
    private val main = Handler(Looper.getMainLooper())
    private val wm = context.getSystemService(Context.WINDOW_SERVICE) as WindowManager
    private var view: OverlayView? = null

    fun attach() = onMain {
        if (view != null) return@onMain
        try {
            val v = OverlayView(context)
            val lp = WindowManager.LayoutParams(
                WindowManager.LayoutParams.MATCH_PARENT,
                WindowManager.LayoutParams.MATCH_PARENT,
                WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY,
                WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or
                    WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE or
                    WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN or
                    WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS or
                    WindowManager.LayoutParams.FLAG_HARDWARE_ACCELERATED,
                PixelFormat.TRANSLUCENT,
            )
            lp.layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_ALWAYS
            lp.title = "HandsTouchOverlay"
            wm.addView(v, lp)
            view = v
        } catch (_: Throwable) {
            view = null
        }
    }

    fun detach() = onMain {
        view?.let { runCatching { wm.removeViewImmediate(it) } }
        view = null
    }

    val isAttached: Boolean get() = view != null

    /** Hide while a screenshot is being captured so indicators never end up in the image. */
    fun setCaptureHidden(hidden: Boolean) = onMain { view?.visibility = if (hidden) View.INVISIBLE else View.VISIBLE }

    fun tap(x: Float, y: Float, label: String?) = onMain {
        val v = view ?: return@onMain
        v.add(TapEffect(v, x, y, 0))
        label?.let { v.add(LabelEffect(v, x, y, it, 0)) }
    }

    fun doubleTap(x: Float, y: Float, label: String?) = onMain {
        val v = view ?: return@onMain
        v.add(TapEffect(v, x, y, 0))
        v.add(TapEffect(v, x, y, 150))
        label?.let { v.add(LabelEffect(v, x, y, it, 0)) }
    }

    fun longPress(x: Float, y: Float, durationMs: Long, label: String?) = onMain {
        val v = view ?: return@onMain
        v.add(LongPressEffect(v, x, y, durationMs))
        label?.let { v.add(LabelEffect(v, x, y, it, 0)) }
    }

    /** Comet trail along [points] (device px), synchronised to [durationMs], starting after [delayMs]. */
    fun trail(points: List<PointF>, delayMs: Long, durationMs: Long, label: String?) = onMain {
        val v = view ?: return@onMain
        if (points.size < 2) return@onMain
        v.add(TrailEffect(v, points, delayMs, durationMs))
        label?.let { v.add(LabelEffect(v, points.first().x, points.first().y, it, 0)) }
    }

    fun pinch(a: List<PointF>, b: List<PointF>, durationMs: Long, label: String?) = onMain {
        val v = view ?: return@onMain
        v.add(TrailEffect(v, a, 0, durationMs))
        v.add(TrailEffect(v, b, 0, durationMs))
        label?.let { v.add(LabelEffect(v, (a[0].x + b[0].x) / 2, (a[0].y + b[0].y) / 2, it, 0)) }
    }

    /** Live activity pill at the top-center ("Tapping", "Thinking…"); null hides it. Fades in/out. */
    fun status(text: String?) = onMain { view?.setStatus(text) }

    fun label(x: Float, y: Float, text: String) = onMain { view?.let { it.add(LabelEffect(it, x, y, text, 0)) } }

    private inline fun onMain(crossinline block: () -> Unit) {
        if (Looper.myLooper() == Looper.getMainLooper()) block() else main.post { block() }
    }

    // ---------------------------------------------------------------- drawing

    private interface Effect {
        /** Draw at [now]; return false when finished. */
        fun draw(c: Canvas, now: Long): Boolean
    }

    private class OverlayView(context: Context) : View(context) {
        val density = context.resources.displayMetrics.density
        val effects = ArrayList<Effect>()
        val loc = IntArray(2)
        val fill = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
        val stroke = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE; strokeCap = Paint.Cap.ROUND }
        val glow = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            shader = RadialGradient(
                0f, 0f, 1f,
                intArrayOf(Color.argb(110, 239, 237, 231), Color.argb(40, 108, 140, 255), Color.TRANSPARENT),
                floatArrayOf(0f, 0.45f, 1f), Shader.TileMode.CLAMP,
            )
        }
        val textPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            color = Color.parseColor("#F2F1EE")
            textSize = 13f * context.resources.displayMetrics.density * context.resources.configuration.fontScale
            typeface = runCatching { context.resources.getFont(R.font.plex_medium) }.getOrDefault(Typeface.DEFAULT_BOLD)
        }
        val tmpRect = RectF()

        init { setWillNotDraw(false); setLayerType(LAYER_TYPE_HARDWARE, null) }

        fun dp(v: Float) = v * density

        private var statusText = ""
        private var statusOn = false
        private var statusAlpha = 0f
        private var statusAt = 0L
        private val pillText = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            color = Color.parseColor("#EDEDE8"); typeface = Typeface.DEFAULT_BOLD
            textSize = 13f * context.resources.displayMetrics.density * context.resources.configuration.fontScale
        }

        fun setStatus(text: String?) {
            if (text != null) statusText = if (text.length > 40) text.take(39) + "…" else text
            if (text != null != statusOn) { statusOn = text != null; statusAt = SystemClock.uptimeMillis() }
            postInvalidateOnAnimation()
        }

        /** Draws the pill and advances its 150 ms fade; returns true while animating. */
        private fun drawStatus(c: Canvas, now: Long): Boolean {
            val target = if (statusOn) 1f else 0f
            val step = (now - statusAt) / 150f
            statusAt = now
            statusAlpha = if (statusAlpha < target) min(target, statusAlpha + step) else max(target, statusAlpha - step)
            if (statusAlpha <= 0f) return false
            val h = dp(32f); val padX = dp(16f)
            val w = pillText.measureText(statusText) + padX * 2
            val left = (width - w) / 2; val top = dp(48f)
            tmpRect.set(left, top, left + w, top + h)
            fill.color = alpha(Color.parseColor("#0D0D0E"), 0.90f * statusAlpha)
            c.drawRoundRect(tmpRect, h / 2, h / 2, fill)
            stroke.strokeWidth = dp(1f); stroke.color = alpha(Color.WHITE, 0.2f * statusAlpha)
            c.drawRoundRect(tmpRect, h / 2, h / 2, stroke)
            pillText.alpha = (255 * statusAlpha).toInt()
            val fm = pillText.fontMetrics
            c.drawText(statusText, left + padX, top + h / 2 - (fm.ascent + fm.descent) / 2, pillText)
            return statusAlpha != target
        }

        fun add(e: Effect) {
            if (effects.size > 40) effects.removeAt(0)
            effects += e
            postInvalidateOnAnimation()
        }

        override fun onDraw(canvas: Canvas) {
            getLocationOnScreen(loc)
            canvas.translate(-loc[0].toFloat(), -loc[1].toFloat())
            val now = SystemClock.uptimeMillis()
            var i = 0
            while (i < effects.size) {
                if (effects[i].draw(canvas, now)) i++ else effects.removeAt(i)
            }
            val animating = drawStatus(canvas, now)
            if (effects.isNotEmpty() || animating) postInvalidateOnAnimation()
        }
    }

    private companion object {
        val OFF_WHITE = Color.parseColor("#EFEDE7")
        val overshoot = OvershootInterpolator(2.2f)
        val decel = DecelerateInterpolator(1.8f)
        fun clamp01(v: Float) = max(0f, min(1f, v))
        fun lerp(a: Float, b: Float, t: Float) = a + (b - a) * t
        fun alpha(base: Int, a: Float) = Color.argb((255 * clamp01(a)).toInt(), Color.red(base), Color.green(base), Color.blue(base))
    }

    /** Soft glow + dot that pops in with overshoot + ring expanding 18dp -> 64dp while fading. */
    private class TapEffect(val v: OverlayView, val x: Float, val y: Float, delay: Long) : Effect {
        private val start = SystemClock.uptimeMillis() + delay
        override fun draw(c: Canvas, now: Long): Boolean {
            val age = now - start
            if (age < 0) return true
            if (age > 620) return false
            // glow
            val gp = clamp01(age / 600f)
            val gr = v.dp(46f) * (0.6f + 0.4f * decel.getInterpolation(gp))
            v.glow.alpha = (255 * (1f - gp)).toInt()
            c.save(); c.translate(x, y); c.scale(gr, gr); c.drawCircle(0f, 0f, 1f, v.glow); c.restore()
            // ring
            val rp = clamp01(age / 550f)
            val rr = lerp(v.dp(18f), v.dp(64f), decel.getInterpolation(rp))
            v.stroke.color = alpha(OFF_WHITE, 0.9f * (1f - rp))
            v.stroke.strokeWidth = v.dp(2.5f) * (1f - 0.5f * rp)
            c.drawCircle(x, y, rr, v.stroke)
            // dot
            val pop = overshoot.getInterpolation(clamp01(age / 200f))
            val s = lerp(0.4f, 1f, pop)
            val da = if (age < 260) 1f else 1f - clamp01((age - 260) / 260f)
            v.fill.color = alpha(OFF_WHITE, da)
            c.drawCircle(x, y, v.dp(9f) * s, v.fill)
            return true
        }
    }

    /** Progress ring that fills clockwise over the press, then ripples. */
    private class LongPressEffect(val v: OverlayView, val x: Float, val y: Float, val duration: Long) : Effect {
        private val start = SystemClock.uptimeMillis()
        override fun draw(c: Canvas, now: Long): Boolean {
            val age = now - start
            val total = duration + 480
            if (age > total) return false
            val p = clamp01(age / duration.toFloat().coerceAtLeast(1f))
            val fade = if (age <= duration) 1f else 1f - clamp01((age - duration) / 300f)
            val pop = overshoot.getInterpolation(clamp01(age / 220f))
            val base = v.dp(28f)
            // glow
            val gr = v.dp(50f)
            v.glow.alpha = (200 * fade * (0.5f + 0.5f * p)).toInt()
            c.save(); c.translate(x, y); c.scale(gr, gr); c.drawCircle(0f, 0f, 1f, v.glow); c.restore()
            // track
            v.stroke.strokeWidth = v.dp(2f); v.stroke.color = alpha(OFF_WHITE, 0.22f * fade)
            c.drawCircle(x, y, base, v.stroke)
            // progress arc
            v.stroke.strokeWidth = v.dp(3.5f); v.stroke.color = alpha(OFF_WHITE, 0.95f * fade)
            v.tmpRect.set(x - base, y - base, x + base, y + base)
            c.drawArc(v.tmpRect, -90f, 360f * (if (age <= duration) p else 1f), false, v.stroke)
            // dot
            v.fill.color = alpha(OFF_WHITE, fade)
            c.drawCircle(x, y, v.dp(9f) * lerp(0.4f, 1f, pop) * (1f + 0.12f * p), v.fill)
            // release ripple
            if (age > duration) {
                val rp = clamp01((age - duration) / 460f)
                v.stroke.strokeWidth = v.dp(2.5f) * (1f - rp * 0.6f)
                v.stroke.color = alpha(OFF_WHITE, 0.8f * (1f - rp))
                c.drawCircle(x, y, lerp(base, v.dp(72f), decel.getInterpolation(rp)), v.stroke)
            }
            return true
        }
    }

    /** Comet trail: tapering stroke following the finger in real time + head dot, fading 400 ms after the end. */
    private class TrailEffect(val v: OverlayView, pts: List<PointF>, val delay: Long, val duration: Long) : Effect {
        private val start = SystemClock.uptimeMillis() + delay
        private val xs = FloatArray(pts.size) { pts[it].x }
        private val ys = FloatArray(pts.size) { pts[it].y }
        private val cum = FloatArray(pts.size).also { for (i in 1 until pts.size) it[i] = it[i - 1] + hypot(xs[i] - xs[i - 1], ys[i] - ys[i - 1]) }
        private val total = cum.last().coerceAtLeast(0.001f)
        private val pos = FloatArray(2)

        private fun at(t: Long, out: FloatArray) {
            val f = clamp01((t - start).toFloat() / duration.coerceAtLeast(1))
            val d = f * total
            var i = 1
            while (i < cum.size - 1 && cum[i] < d) i++
            val seg = (cum[i] - cum[i - 1]).coerceAtLeast(0.001f)
            val u = clamp01((d - cum[i - 1]) / seg)
            out[0] = lerp(xs[i - 1], xs[i], u)
            out[1] = lerp(ys[i - 1], ys[i], u)
        }

        override fun draw(c: Canvas, now: Long): Boolean {
            if (now < start) return true
            val end = start + duration
            val fade = if (now <= end) 1f else 1f - clamp01((now - end) / 400f)
            if (fade <= 0f) return false
            val window = 280L
            val steps = 22
            var px = 0f; var py = 0f
            at(now, pos); px = pos[0]; py = pos[1]
            val hx = px; val hy = py
            val dt = window / steps.toFloat()
            for (k in 1..steps) {
                at(now - (k * dt).toLong(), pos)
                val u = k / steps.toFloat()
                v.stroke.strokeWidth = lerp(v.dp(10f), v.dp(1.5f), u)
                v.stroke.color = alpha(OFF_WHITE, fade * Math.pow((1f - u).toDouble(), 1.5).toFloat() * 0.9f)
                c.drawLine(px, py, pos[0], pos[1], v.stroke)
                px = pos[0]; py = pos[1]
            }
            // head
            val pop = overshoot.getInterpolation(clamp01((now - start) / 180f))
            v.glow.alpha = (230 * fade).toInt()
            val gr = v.dp(34f)
            c.save(); c.translate(hx, hy); c.scale(gr, gr); c.drawCircle(0f, 0f, 1f, v.glow); c.restore()
            v.fill.color = alpha(OFF_WHITE, fade)
            c.drawCircle(hx, hy, v.dp(9f) * lerp(0.4f, 1f, pop), v.fill)
            return true
        }
    }

    /** Small glass chip ("tap", "swipe"...) near the touch for 900 ms. */
    private class LabelEffect(val v: OverlayView, val x: Float, val y: Float, val text: String, delay: Long) : Effect {
        private val start = SystemClock.uptimeMillis() + delay
        override fun draw(c: Canvas, now: Long): Boolean {
            val age = now - start
            if (age < 0) return true
            if (age > 900) return false
            val a = min(clamp01(age / 140f), clamp01((900 - age) / 240f))
            val padX = v.dp(12f); val h = v.dp(28f)
            val w = v.textPaint.measureText(text) + padX * 2
            val rise = (1f - decel.getInterpolation(clamp01(age / 240f))) * v.dp(6f)
            var top = y - v.dp(58f) - h + rise
            if (top < v.dp(40f)) top = y + v.dp(46f) + rise
            var left = x - w / 2
            val maxW = v.width.toFloat().takeIf { it > 0 } ?: Float.MAX_VALUE
            left = left.coerceIn(v.dp(8f), (maxW - w - v.dp(8f)).coerceAtLeast(v.dp(8f)))
            v.tmpRect.set(left, top, left + w, top + h)
            v.fill.color = alpha(Color.parseColor("#161617"), 0.92f * a)
            c.drawRoundRect(v.tmpRect, h / 2, h / 2, v.fill)
            v.stroke.strokeWidth = v.dp(1f); v.stroke.color = alpha(Color.WHITE, 0.14f * a)
            c.drawRoundRect(v.tmpRect, h / 2, h / 2, v.stroke)
            v.textPaint.alpha = (255 * a).toInt()
            val fm = v.textPaint.fontMetrics
            c.drawText(text, left + padX, top + h / 2 - (fm.ascent + fm.descent) / 2, v.textPaint)
            return true
        }
    }
}
