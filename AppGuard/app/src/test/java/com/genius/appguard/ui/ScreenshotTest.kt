package com.genius.appguard.ui

import android.graphics.Bitmap
import android.graphics.Canvas
import android.os.Looper
import android.view.View
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.Box
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.test.core.app.ApplicationProvider
import com.genius.appguard.AppGuardApplication
import com.genius.appguard.data.InstalledApp
import com.genius.appguard.domain.geometry.IntRect
import com.genius.appguard.domain.matching.NodeSnapshot
import com.genius.appguard.domain.model.BlockRule
import com.genius.appguard.domain.model.NodeSignature
import com.genius.appguard.domain.model.OverlayShape
import com.genius.appguard.domain.model.OverlayStyle
import com.genius.appguard.domain.model.ShieldColor
import com.genius.appguard.service.GuardBridge
import com.genius.appguard.service.onRuleCreatedForTest
import com.genius.appguard.service.onServiceConnectedForTest
import com.genius.appguard.service.onServiceDisconnectedForTest
import com.genius.appguard.service.picker.PickerOverlay
import com.genius.appguard.service.picker.PickerSession
import com.genius.appguard.ui.apps.AppsScreen
import com.genius.appguard.ui.components.AmbientBackground
import com.genius.appguard.ui.main.MainActivity
import com.genius.appguard.ui.theme.AppGuardTheme
import kotlinx.coroutines.runBlocking
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.Robolectric
import org.robolectric.RobolectricTestRunner
import org.robolectric.Shadows.shadowOf
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode
import java.io.File

/** Renders key screens to PNG (build/screenshots) so the design can be reviewed without a device. */
@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(sdk = [34], qualifiers = "w400dp-h880dp-xxhdpi")
class ScreenshotTest {

    private val out = File("build/screenshots").apply { mkdirs() }

    private fun save(view: View, name: String) {
        repeat(30) { shadowOf(Looper.getMainLooper()).idleFor(java.time.Duration.ofMillis(50)) }
        val bmp = Bitmap.createBitmap(view.width, view.height, Bitmap.Config.ARGB_8888)
        view.draw(Canvas(bmp))
        File(out, "$name.png").outputStream().use { bmp.compress(Bitmap.CompressFormat.PNG, 100, it) }
    }

    private fun seed(app: AppGuardApplication) = runBlocking {
        val repo = app.container.rules
        repo.upsert(BlockRule("1", "com.whatsapp", "WhatsApp", "زر الملاحظة الصوتية", NodeSignature(viewId = "com.whatsapp:id/voice_note_btn"), OverlayStyle(OverlayShape.CIRCLE, ShieldColor.RED), blockedCount = 12))
        repo.upsert(BlockRule("2", "com.whatsapp", "WhatsApp", "مكالمة فيديو", NodeSignature(contentDescription = "Video call"), OverlayStyle(OverlayShape.CROSS, ShieldColor.AMBER), blockedCount = 3))
        repo.upsert(BlockRule("3", "com.android.chrome", "Chrome", "علامة تبويب جديدة", NodeSignature(viewId = "com.android.chrome:id/new_tab"), OverlayStyle(OverlayShape.ROUNDED, ShieldColor.IVORY), enabled = false))
    }

    @Test fun dashboard_noService() {
        GuardBridge.onServiceDisconnectedForTest()
        val activity = Robolectric.buildActivity(MainActivity::class.java).setup().get()
        save(activity.window.decorView, "01_dashboard_permission")
    }

    @Test fun dashboard_withRules() {
        val app = ApplicationProvider.getApplicationContext<AppGuardApplication>()
        seed(app)
        GuardBridge.onServiceConnectedForTest()
        val activity = Robolectric.buildActivity(MainActivity::class.java).setup().get()
        save(activity.window.decorView, "02_dashboard_rules")
        GuardBridge.onServiceDisconnectedForTest()
    }

    @Test fun editor() {
        val app = ApplicationProvider.getApplicationContext<AppGuardApplication>()
        seed(app)
        GuardBridge.onServiceConnectedForTest()
        GuardBridge.onRuleCreatedForTest("1")
        val activity = Robolectric.buildActivity(MainActivity::class.java).setup().get()
        save(activity.window.decorView, "03_editor")
        GuardBridge.onServiceDisconnectedForTest()
    }

    @Test fun apps() {
        val activity = Robolectric.buildActivity(ComponentActivity::class.java).setup().get()
        activity.setContent {
            AppGuardTheme {
                AmbientBackground {
                    Box(Modifier.statusBarsPadding()) {
                        AppsScreen(
                            apps = listOf(
                                InstalledApp("com.whatsapp", "WhatsApp", false),
                                InstalledApp("com.android.chrome", "Chrome", false),
                                InstalledApp("org.telegram.messenger", "Telegram", false),
                                InstalledApp("com.instagram.android", "Instagram", false),
                                InstalledApp("com.android.settings", "الإعدادات", true),
                            ),
                            ruleCounts = mapOf("com.whatsapp" to 2),
                            contentPadding = PaddingValues(16.dp),
                            onAppClick = {},
                        )
                    }
                }
            }
        }
        save(activity.window.decorView, "04_apps")
    }

    @Test fun picker() {
        val activity = Robolectric.buildActivity(ComponentActivity::class.java).setup().get()
        val d = activity.resources.displayMetrics
        val w = d.widthPixels; val h = d.heightPixels
        val send = NodeSnapshot(IntRect(w - 190, h - 260, w - 40, h - 110), "com.whatsapp:id/voice_note_btn", "android.widget.ImageButton", null, "Voice message", clickable = true)
        val nodes = listOf(
            NodeSnapshot(IntRect(40, 140, w - 40, 300), null, "android.widget.TextView", "Ahmed", null, clickable = true),
            NodeSnapshot(IntRect(w - 200, 140, w - 60, 300), "com.whatsapp:id/call", "android.widget.ImageButton", null, "Call", clickable = true),
            NodeSnapshot(IntRect(40, h - 260, w - 220, h - 110), "com.whatsapp:id/entry", "android.widget.EditText", null, null, clickable = true),
            send,
        )
        val session = PickerSession("com.whatsapp", "WhatsApp", nodes, w, h)
        activity.setContent {
            AppGuardTheme {
                Box {
                    // Stand-in for the app underneath.
                    AmbientBackground {}
                    PickerOverlay(session, onConfirm = {}, onCancel = {})
                }
            }
        }
        save(activity.window.decorView, "05_picker_idle")
    }
}
