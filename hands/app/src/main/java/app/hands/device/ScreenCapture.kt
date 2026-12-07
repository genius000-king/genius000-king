package app.hands.device

import android.accessibilityservice.AccessibilityService
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.RectF
import android.os.SystemClock
import android.util.Log
import android.view.Display
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.suspendCancellableCoroutine
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext
import java.io.ByteArrayOutputStream
import java.util.concurrent.Executors
import kotlin.coroutines.resume
import kotlin.coroutines.resumeWithException

/** AccessibilityService.takeScreenshot wrapper: rate limit, overlay hiding, scaling, grid (SPEC §2.4). */
class ScreenCapture(private val service: AccessibilityService, private val overlay: TouchOverlay) {
    private val mutex = Mutex()
    private val throttle = CaptureThrottle()
    private val executor = Executors.newSingleThreadExecutor()

    private class Failure(val code: Int) : Exception("takeScreenshot failed: $code")

    suspend fun capture(mapper: CoordMapper, options: ShotOptions): Screenshot = mutex.withLock {
        var raw: Bitmap? = null
        var attempts = 0
        while (raw == null) {
            val wait = throttle.waitMs(SystemClock.elapsedRealtime())
            if (wait > 0) delay(wait) // wait only the remainder of the window, do not fail
            val hide = overlay.isAttached
            try {
                if (hide) { overlay.setCaptureHidden(true); delay(40) } // ~2 frames
                throttle.mark(SystemClock.elapsedRealtime()) // the system measures from the request, not the reply
                raw = takeOnce()
            } catch (f: Failure) {
                if (f.code == ERROR_INTERVAL_TOO_SHORT) {
                    throttle.intervalTooShort(SystemClock.elapsedRealtime())
                    if (attempts++ < 3) continue
                }
                throw DeviceException(describe(f.code))
            } finally {
                if (hide) overlay.setCaptureHidden(false)
            }
        }
        withContext(Dispatchers.Default) { process(raw!!, mapper, options) }
    }

    private suspend fun takeOnce(): Bitmap = suspendCancellableCoroutine { cont ->
        service.takeScreenshot(Display.DEFAULT_DISPLAY, executor, object : AccessibilityService.TakeScreenshotCallback {
            override fun onSuccess(result: AccessibilityService.ScreenshotResult) {
                try {
                    val hb = result.hardwareBuffer
                    val hw = Bitmap.wrapHardwareBuffer(hb, result.colorSpace)
                    val soft = hw?.copy(Bitmap.Config.ARGB_8888, false)
                    hw?.recycle()
                    hb.close()
                    if (soft == null) cont.resumeWithException(DeviceException("Could not read the screenshot buffer"))
                    else cont.resume(soft)
                } catch (t: Throwable) {
                    cont.resumeWithException(DeviceException("Screenshot conversion failed: ${t.message}"))
                }
            }

            override fun onFailure(errorCode: Int) { cont.resumeWithException(Failure(errorCode)) }
        })
    }

    private fun describe(code: Int) = when (code) {
        ERROR_INTERVAL_TOO_SHORT -> "Screenshot rate limit hit; try again in a second."
        2 -> "Screenshots are not permitted: the accessibility service lacks the capture capability."
        4 -> "Invalid display for screenshot."
        5 -> "The foreground window blocks screenshots (secure window)."
        else -> "The system could not take a screenshot (code $code)."
    }

    /** One reusable destination buffer + output stream: avoids a ~4-8 MB allocation per screenshot (less GC). */
    private var scratch: Bitmap? = null
    private val scratchPaint = Paint(Paint.FILTER_BITMAP_FLAG)
    private val encoded = ByteArrayOutputStream(512 * 1024)

    /** Runs on Dispatchers.Default (never the main thread); serialized by [mutex], so the buffers are safe to reuse. */
    private fun process(src: Bitmap, mapper: CoordMapper, options: ShotOptions): Screenshot {
        val t0 = SystemClock.elapsedRealtime()
        val w = mapper.imageW; val h = mapper.imageH
        var dst = scratch
        if (dst == null || dst.isRecycled || dst.width != w || dst.height != h) {
            dst?.recycle()
            dst = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888)
            scratch = dst
        }
        Canvas(dst).drawBitmap(src, android.graphics.Rect(0, 0, src.width, src.height), android.graphics.Rect(0, 0, w, h), scratchPaint)
        src.recycle()
        val t1 = SystemClock.elapsedRealtime()
        val black = looksBlack(dst)
        if (options.grid) drawGrid(Canvas(dst), w, h)
        val png = options.format.equals("png", ignoreCase = true)
        val quality = if (png) 100 else options.quality.coerceIn(1, 100)
        encoded.reset()
        dst.compress(if (png) Bitmap.CompressFormat.PNG else Bitmap.CompressFormat.JPEG, quality, encoded)
        val bytes = encoded.toByteArray()
        val t2 = SystemClock.elapsedRealtime()
        Log.i("HandsShot", "scale ${t1 - t0} ms, encode ${t2 - t1} ms, ${w}x$h ${if (png) "png" else "jpeg q$quality"}, ${bytes.size / 1024} KB")
        return Screenshot(
            bytes, if (png) "image/png" else "image/jpeg", w, h,
            encodeMs = t2 - t1,
            note = if (black) "Warning: the image is almost completely black. The foreground app probably blocks screenshots (FLAG_SECURE), or the screen is off." else null,
        )
    }

    private fun looksBlack(b: Bitmap): Boolean {
        val nx = 16; val ny = 32
        for (i in 0 until nx) for (j in 0 until ny) {
            val c = b.getPixel((b.width - 1) * i / (nx - 1), (b.height - 1) * j / (ny - 1))
            if (Color.red(c) + Color.green(c) + Color.blue(c) > 24) return false
        }
        return true
    }

    /** Thin 1px lines every 100 image-px at 35% alpha, labelled in small boxes on the edges. */
    private fun drawGrid(c: Canvas, w: Int, h: Int) {
        val line = Paint().apply { color = Color.argb(89, 255, 255, 255); strokeWidth = 1f; isAntiAlias = false }
        val box = Paint(Paint.ANTI_ALIAS_FLAG).apply { color = Color.argb(200, 13, 13, 14) }
        val text = Paint(Paint.ANTI_ALIAS_FLAG).apply { color = Color.WHITE; textSize = (w / 52f).coerceIn(11f, 26f) }
        val pad = text.textSize * 0.3f
        val r = RectF()
        fun label(s: String, x: Float, y: Float) {
            val tw = text.measureText(s)
            r.set(x, y, x + tw + pad * 2, y + text.textSize + pad * 2)
            c.drawRoundRect(r, pad, pad, box)
            c.drawText(s, x + pad, y + pad + text.textSize * 0.85f, text)
        }
        var x = 100
        while (x < w) { c.drawLine(x.toFloat(), 0f, x.toFloat(), h.toFloat(), line); label("$x", x + 2f, 2f); x += 100 }
        var y = 100
        while (y < h) { c.drawLine(0f, y.toFloat(), w.toFloat(), y.toFloat(), line); label("$y", 2f, y + 2f); y += 100 }
    }

    companion object {
        private const val ERROR_INTERVAL_TOO_SHORT = 3
    }
}
