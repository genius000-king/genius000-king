package app.hands.ui

import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.ui.Modifier
import androidx.compose.ui.test.assertIsDisplayed
import com.github.takahirom.roborazzi.captureRoboImage
import androidx.compose.ui.test.getBoundsInRoot
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.onRoot
import androidx.compose.ui.unit.dp
import app.hands.ui.components.PillSegmented
import app.hands.ui.theme.HandsTheme
import org.junit.Assert.assertEquals
import org.junit.Rule
import org.junit.Test

/** The segmented control must show every label and put the sliding indicator under the selected one (LTR + RTL). */
abstract class SegmentedPixelBase {
    @get:Rule val rule = createComposeRule()

    @Test fun indicatorCoversSelectedItemOnBothTabs() {
        val sel = mutableIntStateOf(0)
        rule.setContent {
            HandsTheme { Box(Modifier.fillMaxWidth().background(androidx.compose.ui.graphics.Color(0xFF0D0D0E)).padding(20.dp)) { PillSegmented(listOf("AAA", "BBB"), sel.intValue, { sel.intValue = it }, fill = true, modifier = Modifier.fillMaxWidth()) } }
        }
        val labels = listOf("AAA", "BBB")
        for (i in 0..1) {
            sel.intValue = i
            rule.mainClock.advanceTimeBy(1500)
            rule.onNodeWithText(labels[0]).assertIsDisplayed()
            rule.onNodeWithText(labels[1]).assertIsDisplayed()
            val file = "build/seg_${this::class.simpleName}_$i.png"
            rule.onRoot().captureRoboImage(file)
            val bmp = android.graphics.BitmapFactory.decodeFile(file)
            val density = bmp.width / rule.onRoot().getBoundsInRoot().let { it.right.value - it.left.value }
            fun lightAt(node: String): Boolean {
                val b = rule.onNodeWithText(node).getBoundsInRoot()
                val x = ((b.left.value + 12f) * density).toInt()
                val y = (((b.top.value + b.bottom.value) / 2f) * density).toInt()
                val v = android.graphics.Color.red(bmp.getPixel(x, y))
                return v > 200 // pill colour is #EFEDE7
            }
            assertEquals("selected item $i must sit on the pill", true, lightAt(labels[i]))
            assertEquals("other item must not", false, lightAt(labels[1 - i]))
        }
    }
}
