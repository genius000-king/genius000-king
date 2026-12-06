package app.hands.device

import android.accessibilityservice.AccessibilityService
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.RectF
import android.os.SystemClock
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
    private var lastAt = 0L
    private val executor = Executors.newSingleThreadExecutor()

    private class Failure(val code: Int) : Exception("takeScreenshot failed: $code")

    suspend fun capture(mapper: CoordMapper, options: ShotOptions): Screenshot = mutex.withLock {
        var raw: Bitmap? = null
        var attempts = 0
        while (raw == null) {
            val wait = lastAt + MIN_INTERVAL_MS - SystemClock.elapsedRealtime()
            if (wait > 0) delay(wait) // wait, do not fail
            val hide = overlay.isAttached
            try {
                if (hide) { overlay.setCaptureHidden(true); delay(40) } // ~2 frames
                raw = takeOnce()
            } catch (f: Failure) {
                lastAt = SystemClock.elapsedRealtime()
                if (f.code == ERROR_INTERVAL_TOO_SHORT && attempts++ < 3) continue
                throw DeviceException(describe(f.code))
            } finally {
                if (hide) overlay.setCaptureHidden(false)
            }
            lastAt = SystemClock.elapsedRealtime()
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

    private fun process(src: Bitmap, mapper: CoordMapper, options: ShotOptions): Screenshot {
        var bmp = src
        if (bmp.width != mapper.imageW || bmp.height != mapper.imageH) {
            val scaled = Bitmap.createScaledBitmap(bmp, mapper.imageW, mapper.imageH, true)
            if (scaled !== bmp) bmp.recycle()
            bmp = scaled
        }
        val black = looksBlack(bmp)
        if (options.grid) {
            val mutable = if (bmp.isMutable) bmp else bmp.copy(Bitmap.Config.ARGB_8888, true).also { bmp.recycle() }
            drawGrid(Canvas(mutable), mutable.width, mutable.height)
            bmp = mutable
        }
        val png = options.format.equals("png", ignoreCase = true)
        val out = ByteArrayOutputStream(if (png) 1 shl 20 else 256 * 1024)
        bmp.compress(if (png) Bitmap.CompressFormat.PNG else Bitmap.CompressFormat.JPEG, if (png) 100 else 85, out)
        val w = bmp.width; val h = bmp.height
        bmp.recycle()
        return Screenshot(
            out.toByteArray(), if (png) "image/png" else "image/jpeg", w, h,
            if (black) "Warning: the image is almost completely black. The foreground app probably blocks screenshots (FLAG_SECURE), or the screen is off." else null,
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
        const val MIN_INTERVAL_MS = 1050L
        private const val ERROR_INTERVAL_TOO_SHORT = 3
    }
}
