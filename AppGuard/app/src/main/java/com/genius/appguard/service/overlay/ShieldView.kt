package com.genius.appguard.service.overlay

import android.animation.ValueAnimator
import android.annotation.SuppressLint
import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.RectF
import android.os.Build
import android.os.SystemClock
import android.view.HapticFeedbackConstants
import android.view.MotionEvent
import android.view.View
import android.view.animation.DecelerateInterpolator
import android.view.animation.OvershootInterpolator
import com.genius.appguard.domain.model.OverlayShape
import com.genius.appguard.domain.model.OverlayStyle
import kotlin.math.min

/**
 * The shield itself: a plain View (no Compose) because there can be many of them and they are
 * moved on every scroll frame. It swallows every touch that lands on it, so the element below
 * never receives the tap, and reports the attempt.
 */
@SuppressLint("ViewConstructor")
class ShieldView(
    context: Context,
    private val onBlocked: () -> Unit,
) : View(context) {

    var style: OverlayStyle = OverlayStyle()
        set(value) {
            if (field != value) { field = value; invalidate() }
        }

    private val density = resources.displayMetrics.density
    private val fill = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
    private val stroke = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE; strokeCap = Paint.Cap.ROUND }
    private val rect = RectF()
    private var pulse = 0f
    private var lastBlockAt: Long? = null

    init { appear() }

    /** Quick entrance. Purely visual: the window blocks touches from its first frame. */
    fun appear() {
        alpha = 0.35f
        scaleX = 0.94f; scaleY = 0.94f
        animate().alpha(1f).scaleX(1f).scaleY(1f).setDuration(110).setInterpolator(DecelerateInterpolator()).start()
    }

    @SuppressLint("ClickableViewAccessibility")
    override fun onTouchEvent(event: MotionEvent): Boolean {
        if (event.actionMasked == MotionEvent.ACTION_DOWN) {
            val now = SystemClock.uptimeMillis()
            playPulse()
            if (style.vibrate) {
                performHapticFeedback(
                    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) HapticFeedbackConstants.REJECT
                    else HapticFeedbackConstants.LONG_PRESS,
                )
            }
            val last = lastBlockAt
            if (last == null || now - last > REPORT_DEBOUNCE_MS) {
                lastBlockAt = now
                onBlocked()
            }
        }
        // Consume everything: down, move, up, long-press. Nothing reaches the app underneath.
        return true
    }

    private fun playPulse() {
        ValueAnimator.ofFloat(1f, 0f).apply {
            duration = 420
            interpolator = DecelerateInterpolator()
            addUpdateListener { pulse = it.animatedValue as Float; invalidate() }
            start()
        }
        scaleX = 0.92f; scaleY = 0.92f
        animate().scaleX(1f).scaleY(1f).setDuration(320).setInterpolator(OvershootInterpolator(3f)).start()
    }

    override fun onDraw(canvas: Canvas) {
        val w = width.toFloat(); val h = height.toFloat()
        if (w <= 0f || h <= 0f) return
        val accent = (style.color.argb and 0xFFFFFFFF).toInt()
        val opacity = style.opacity.coerceIn(0.15f, 1f)
        val inset = 1.5f * density
        rect.set(inset, inset, w - inset, h - inset)
        val corner = min(min(w, h) / 2f, 16f * density)

        when (style.shape) {
            OverlayShape.ROUNDED -> {
                fill.color = withAlpha(BASE, opacity)
                canvas.drawRoundRect(rect, corner, corner, fill)
                strokeRing(canvas, accent, opacity) { canvas.drawRoundRect(rect, corner, corner, it) }
                drawNoEntry(canvas, accent, opacity, w / 2f, h / 2f, min(w, h))
            }
            OverlayShape.CIRCLE -> {
                // The touch area stays the full element; the visible mark is the inscribed circle.
                fill.color = withAlpha(BASE, opacity * 0.35f)
                canvas.drawRoundRect(rect, corner, corner, fill)
                val r = min(w, h) / 2f - inset
                fill.color = withAlpha(BASE, opacity)
                canvas.drawCircle(w / 2f, h / 2f, r, fill)
                strokeRing(canvas, accent, opacity) { canvas.drawCircle(w / 2f, h / 2f, r, it) }
                drawNoEntry(canvas, accent, opacity, w / 2f, h / 2f, r * 2f)
            }
            OverlayShape.CROSS -> {
                fill.color = withAlpha(accent, opacity * 0.18f)
                canvas.drawRoundRect(rect, corner, corner, fill)
                stroke.color = withAlpha(accent, opacity * 0.6f)
                stroke.strokeWidth = 1.2f * density
                canvas.drawRoundRect(rect, corner, corner, stroke)
                val m = min(w, h) * 0.22f
                stroke.color = withAlpha(accent, (opacity + 0.2f).coerceAtMost(1f))
                stroke.strokeWidth = (min(w, h) * 0.07f).coerceIn(2.5f * density, 6f * density)
                canvas.drawLine(m, m, w - m, h - m, stroke)
                canvas.drawLine(w - m, m, m, h - m, stroke)
            }
        }
        if (pulse > 0f) {
            fill.color = withAlpha(accent, 0.35f * pulse)
            canvas.drawRoundRect(rect, corner, corner, fill)
        }
    }

    private inline fun strokeRing(canvas: Canvas, accent: Int, opacity: Float, draw: (Paint) -> Unit) {
        stroke.color = withAlpha(accent, (opacity + 0.15f).coerceAtMost(1f))
        stroke.strokeWidth = 1.6f * density
        draw(stroke)
    }

    /** ⦸ glyph: ring with a diagonal bar, sized to the element. */
    private fun drawNoEntry(canvas: Canvas, accent: Int, opacity: Float, cx: Float, cy: Float, span: Float) {
        val r = (span * 0.22f).coerceIn(6f * density, 15f * density)
        if (span < 18f * density) return
        stroke.color = withAlpha(accent, (opacity + 0.2f).coerceAtMost(1f))
        stroke.strokeWidth = (r * 0.22f).coerceAtLeast(1.6f * density)
        canvas.drawCircle(cx, cy, r, stroke)
        val d = r * 0.7071f
        canvas.drawLine(cx - d, cy - d, cx + d, cy + d, stroke)
    }

    private fun withAlpha(color: Int, alpha: Float): Int =
        Color.argb((alpha.coerceIn(0f, 1f) * 255).toInt(), Color.red(color), Color.green(color), Color.blue(color))

    companion object {
        private val BASE = Color.rgb(0x14, 0x14, 0x14)
        /** Hammering the shield should not flood the screen with bubbles or inflate the counter. */
        private const val REPORT_DEBOUNCE_MS = 700L
    }
}
