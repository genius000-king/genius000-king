package app.hands.ui

import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Path
import android.graphics.drawable.AdaptiveIconDrawable
import androidx.core.content.ContextCompat
import androidx.test.core.app.ApplicationProvider
import app.hands.R
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode
import java.io.File

/**
 * Renders the REAL adaptive launcher icon (the vector drawables) into docs/icon-512.png, plus circle-masked and
 * monochrome previews for review. Run with the screenshot flags (needs NATIVE graphics).
 */
@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(sdk = [34], qualifiers = "xxhdpi")
class IconExportTest {
    private fun render(res: Int, size: Int, circle: Boolean = false, mono: Boolean = false): Bitmap {
        val ctx = ApplicationProvider.getApplicationContext<android.content.Context>()
        val d = ContextCompat.getDrawable(ctx, res) as AdaptiveIconDrawable
        val bmp = Bitmap.createBitmap(size, size, Bitmap.Config.ARGB_8888)
        val c = Canvas(bmp)
        if (circle) c.clipPath(Path().apply { addCircle(size / 2f, size / 2f, size / 2f, Path.Direction.CW) })
        if (mono) {
            c.drawColor(0xFFD9D4C7.toInt())
            val m = d.monochrome!!.mutate()
            m.setTint(0xFF2B2A27.toInt())
            m.setBounds(-size / 4, -size / 4, size + size / 4, size + size / 4) // layers are 108dp for a 72dp window
            m.draw(c)
        } else {
            d.setBounds(0, 0, size, size)
            d.draw(c)
        }
        return bmp
    }

    private fun save(b: Bitmap, f: File) { f.parentFile?.mkdirs(); f.outputStream().use { b.compress(Bitmap.CompressFormat.PNG, 100, it) } }

    @Test fun exportIcon() {
        val full = render(R.mipmap.ic_launcher, 512)
        save(full, File("../docs/icon-512.png"))
        save(render(R.mipmap.ic_launcher, 512, circle = true), File("build/icon-preview/circle.png"))
        save(render(R.mipmap.ic_launcher, 96, circle = true), File("build/icon-preview/circle96.png"))
        save(render(R.mipmap.ic_launcher, 512, mono = true), File("build/icon-preview/mono.png"))
        assertTrue(File("../docs/icon-512.png").length() > 5_000)
    }
}
