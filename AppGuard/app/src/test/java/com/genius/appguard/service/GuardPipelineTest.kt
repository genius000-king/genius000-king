package com.genius.appguard.service

import android.content.Context
import android.graphics.Rect
import android.os.Looper
import android.os.SystemClock
import android.view.MotionEvent
import android.view.View
import android.view.WindowManager
import android.view.accessibility.AccessibilityEvent
import android.view.accessibility.AccessibilityNodeInfo
import android.view.accessibility.AccessibilityWindowInfo
import androidx.test.core.app.ApplicationProvider
import com.genius.appguard.AppGuardApplication
import com.genius.appguard.domain.model.BlockRule
import com.genius.appguard.domain.model.NodeSignature
import com.genius.appguard.domain.model.OverlayStyle
import com.genius.appguard.service.overlay.ShieldView
import kotlinx.coroutines.runBlocking
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.Robolectric
import org.robolectric.RobolectricTestRunner
import org.robolectric.Shadows.shadowOf
import org.robolectric.annotation.Config
import com.genius.appguard.service.overlay.OverlayController
import org.robolectric.shadows.ShadowAccessibilityNodeInfo
import org.robolectric.shadows.ShadowAccessibilityRecord
import org.robolectric.shadows.ShadowAccessibilityWindowInfo
import org.robolectric.shadows.ShadowWindowManagerImpl
import org.robolectric.shadow.api.Shadow

/**
 * End-to-end through the real code path:
 * AccessibilityService → GuardEngine → ScreenScanner → NodeMatcher → VisibleArea → OverlayController → WindowManager.
 * Only the screen content (windows + node tree) is faked.
 */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [34])
class GuardPipelineTest {

    private lateinit var app: AppGuardApplication
    private lateinit var service: GuardAccessibilityService
    private val target = "com.target.chat"

    @Before fun setUp() {
        app = ApplicationProvider.getApplicationContext()
        service = Robolectric.setupService(GuardAccessibilityService::class.java)
        // onServiceConnected is protected in AccessibilityService; call our override directly.
        GuardAccessibilityService::class.java.getDeclaredMethod("onServiceConnected").apply { isAccessible = true }.invoke(service)
    }

    @After fun tearDown() {
        service.onDestroy()
        GuardBridge.cancelPick()
    }

    // ------------------------------------------------------------------ fake screen

    private fun node(bounds: Rect, id: String? = null, desc: String? = null, clickable: Boolean = false, pkg: String = target) =
        AccessibilityNodeInfo.obtain().apply {
            setBoundsInScreen(bounds)
            isVisibleToUser = true
            isClickable = clickable
            packageName = pkg
            className = if (clickable) "android.widget.ImageButton" else "android.widget.FrameLayout"
            id?.let { viewIdResourceName = it }
            desc?.let { contentDescription = it }
        }

    private fun AccessibilityNodeInfo.add(vararg children: AccessibilityNodeInfo) = apply {
        val s = Shadow.extract<ShadowAccessibilityNodeInfo>(this)
        children.forEach { s.addChild(it) }
    }

    private fun window(root: AccessibilityNodeInfo?, bounds: Rect, layer: Int, type: Int = AccessibilityWindowInfo.TYPE_APPLICATION) =
        AccessibilityWindowInfo.obtain().apply {
            val s = Shadow.extract<ShadowAccessibilityWindowInfo>(this)
            root?.let { s.setRoot(it) }
            s.setBoundsInScreen(bounds)
            s.setLayer(layer)
            s.setType(type)
        }

    private val screen = Rect(0, 0, 1080, 2400)
    private val margin get() = (10 * app.resources.displayMetrics.density).toInt()
    /** Element grown by the invisible touch margin, kept inside the app window. */
    private fun touch(r: Rect, window: Rect = screen) = Rect(
        maxOf(r.left - margin, window.left), maxOf(r.top - margin, window.top),
        minOf(r.right + margin, window.right), minOf(r.bottom + margin, window.bottom),
    )
    private val sendBounds = Rect(940, 2200, 1060, 2320)

    private fun chatScreen(send: Rect = sendBounds, pkg: String = target): AccessibilityNodeInfo {
        val root = node(screen, pkg = pkg)
        root.add(
            node(Rect(0, 0, 1080, 200), id = "$pkg:id/toolbar"),
            node(Rect(900, 40, 1060, 160), id = "$pkg:id/call", desc = "Call", clickable = true, pkg = pkg),
            node(send, id = "$pkg:id/send", desc = "Send", clickable = true, pkg = pkg),
        )
        return root
    }

    private fun showWindows(vararg windows: AccessibilityWindowInfo) {
        shadowOf(service).setWindows(windows.toList())
        service.onAccessibilityEvent(AccessibilityEvent.obtain(AccessibilityEvent.TYPE_WINDOWS_CHANGED))
    }

    private fun addRule(rule: BlockRule) = runBlocking { app.container.rules.upsert(rule) }

    private fun labelRule(id: String = "r1", style: OverlayStyle = OverlayStyle(paddingDp = 0)) = BlockRule(
        id = id, packageName = target, appLabel = "Chat", name = "Send",
        signature = NodeSignature(contentDescription = "Send", className = "android.widget.ImageButton"),
        style = style,
    )

    private fun windows(): List<View> {
        val wm = service.getSystemService(Context.WINDOW_SERVICE) as WindowManager
        return Shadow.extract<ShadowWindowManagerImpl>(wm).views
    }

    /** Shields on screen (pooled windows parked off-screen are not counted). */
    private fun shields(): List<View> = allShieldWindows().filter { (it.layoutParams as WindowManager.LayoutParams).x != OverlayController.PARK }
    private fun allShieldWindows(): List<View> = windows().filterIsInstance<ShieldView>()

    private fun curtain(): View? = windows().firstOrNull { (it.layoutParams as WindowManager.LayoutParams).title == "AppGuard:curtain" }
    private fun curtainUp() = curtain()?.let { (it.layoutParams as WindowManager.LayoutParams).x != OverlayController.PARK } == true

    private fun event(type: Int, pkg: String = target, source: AccessibilityNodeInfo? = null) = AccessibilityEvent.obtain(type).apply {
        packageName = pkg
        source?.let { Shadow.extract<ShadowAccessibilityRecord>(this).setSourceNode(it) }
    }

    /** Run the main looper and move Robolectric's (otherwise frozen) clock along with real time. */
    private fun tick() = shadowOf(Looper.getMainLooper()).idleFor(java.time.Duration.ofMillis(15))

    /** Pump the main looper while the background scan thread works. */
    private fun waitFor(timeoutMs: Long = 4000, condition: () -> Boolean) {
        val end = SystemClock.uptimeMillis() + timeoutMs
        val realEnd = System.currentTimeMillis() + timeoutMs
        while (System.currentTimeMillis() < realEnd) {
            tick()
            if (condition()) return
            Thread.sleep(15)
        }
        shadowOf(Looper.getMainLooper()).idle()
        assertTrue("condition not met in ${timeoutMs}ms (uptime ${end})", condition())
    }

    private fun View.rect(): Rect {
        val p = layoutParams as WindowManager.LayoutParams
        return Rect(p.x, p.y, p.x + p.width, p.y + p.height)
    }

    // ------------------------------------------------------------------ tests

    @Test fun `shield is placed exactly over the element and is a touchable accessibility overlay`() {
        addRule(labelRule())
        showWindows(window(chatScreen(), screen, layer = 1))
        waitFor { shields().size == 1 }

        val shield = shields().single()
        assertEquals(touch(sendBounds), shield.rect())
        val p = shield.layoutParams as WindowManager.LayoutParams
        assertEquals(WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY, p.type)
        assertEquals(0, p.flags and WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE)
    }

    @Test fun `touching the shield is consumed and counted as a blocked attempt`() {
        addRule(labelRule())
        showWindows(window(chatScreen(), screen, layer = 1))
        waitFor { shields().size == 1 }

        val down = MotionEvent.obtain(0, 0, MotionEvent.ACTION_DOWN, 10f, 10f, 0)
        val up = MotionEvent.obtain(0, 10, MotionEvent.ACTION_UP, 10f, 10f, 0)
        val shield = shields().single()
        assertTrue("shield must consume DOWN", shield.dispatchTouchEvent(down))
        assertTrue("shield must consume UP", shield.dispatchTouchEvent(up))
        waitFor { app.container.rules.rules.value.single().blockedCount == 1L }
    }

    @Test fun `shield follows the element when it moves`() {
        addRule(labelRule())
        showWindows(window(chatScreen(), screen, layer = 1))
        waitFor { shields().size == 1 }

        val moved = Rect(940, 1500, 1060, 1620)
        showWindows(window(chatScreen(send = moved), screen, layer = 1))
        waitFor { shields().singleOrNull()?.rect() == touch(moved) }
    }

    @Test fun `keyboard above the element trims the shield so the keyboard stays usable`() {
        addRule(labelRule())
        val keyboard = window(null, Rect(0, 2260, 1080, 2400), layer = 5, type = AccessibilityWindowInfo.TYPE_INPUT_METHOD)
        showWindows(window(chatScreen(), screen, layer = 1), keyboard)
        // Element + margin, but cut at the keyboard's top edge.
        waitFor { shields().singleOrNull()?.rect() == Rect(940 - margin, 2200 - margin, 1060 + margin, 2260) }
    }

    @Test fun `shield disappears when the target app leaves the screen`() {
        addRule(labelRule())
        showWindows(window(chatScreen(), screen, layer = 1))
        waitFor { shields().size == 1 }

        showWindows(window(chatScreen(pkg = "com.other.app"), screen, layer = 1))
        waitFor { shields().isEmpty() }
    }

    @Test fun `master switch and per-rule switch remove shields`() {
        addRule(labelRule())
        showWindows(window(chatScreen(), screen, layer = 1))
        waitFor { shields().size == 1 }

        runBlocking { app.container.rules.setEnabled("r1", false) }
        waitFor { shields().isEmpty() }
        runBlocking { app.container.rules.setEnabled("r1", true) }
        waitFor { shields().size == 1 }
        runBlocking { app.container.rules.updateSettings { it.copy(protectionEnabled = false) } }
        waitFor { shields().isEmpty() }
    }

    @Test fun `id based rule finds its element by resource id`() {
        addRule(labelRule(id = "label"))
        addRule(
            BlockRule(
                id = "byId", packageName = target, appLabel = "Chat", name = "Call",
                signature = NodeSignature(viewId = "$target:id/call"), style = OverlayStyle(paddingDp = 0),
            ),
        )
        showWindows(window(chatScreen(), screen, layer = 1))
        waitFor { shields().size == 2 }
        assertTrue(shields().any { it.rect() == touch(Rect(900, 40, 1060, 160)) })
    }

    @Test fun `padding grows the shield but never past the app window`() {
        addRule(labelRule(style = OverlayStyle(paddingDp = 16)))
        val density = app.resources.displayMetrics.density
        val pad = (16 * density).toInt() + margin
        showWindows(window(chatScreen(), screen, layer = 1))
        waitFor { shields().size == 1 }
        val r = shields().single().rect()
        assertEquals(sendBounds.left - pad, r.left)
        assertEquals(minOf(sendBounds.right + pad, 1080), r.right)
        assertEquals(minOf(sendBounds.bottom + pad, 2400), r.bottom)
    }

    // ------------------------------------------------------------------ fail-closed layers

    @Test fun `a new screen of the guarded app is covered instantly, then uncovered once shields are placed`() {
        addRule(labelRule())
        shadowOf(service).setWindows(listOf(window(chatScreen(), screen, layer = 1)))
        waitFor { app.container.rules.rules.value.isNotEmpty() }

        service.onAccessibilityEvent(event(AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED))
        // Synchronous: before the main looper even runs, the whole screen already eats touches.
        assertTrue("curtain must be up immediately", curtainUp())
        assertEquals(ScreenMetrics.size(service).first, (curtain()!!.layoutParams as WindowManager.LayoutParams).width)
        assertTrue(curtain()!!.dispatchTouchEvent(MotionEvent.obtain(0, 0, MotionEvent.ACTION_DOWN, 500f, 500f, 0)))

        waitFor { shields().size == 1 && !curtainUp() }
    }

    @Test fun `screens of other apps never raise the curtain`() {
        addRule(labelRule())
        service.onAccessibilityEvent(event(AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED, pkg = "com.other.app"))
        assertFalse(curtainUp())
    }

    @Test fun `a leaked click freezes the screen and undoes the screen it opens`() {
        addRule(labelRule())
        showWindows(window(chatScreen(), screen, layer = 1))
        waitFor { shields().size == 1 }

        val leaked = node(sendBounds, id = "$target:id/send", desc = "Send", clickable = true)
        service.onAccessibilityEvent(event(AccessibilityEvent.TYPE_VIEW_CLICKED, source = leaked))
        // No Back yet: pressing it now would close the current chat, not what the tap opens.
        assertTrue(shadowOf(service).globalActionsPerformed.isEmpty())
        assertTrue("further taps are frozen", curtainUp())

        // ~200 ms later the tap's screen appears → that is what gets closed.
        service.onAccessibilityEvent(event(AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED))
        assertEquals(listOf(android.accessibilityservice.AccessibilityService.GLOBAL_ACTION_BACK), shadowOf(service).globalActionsPerformed)
        waitFor { app.container.rules.rules.value.single().blockedCount == 1L }
        // Only once.
        service.onAccessibilityEvent(event(AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED))
        assertEquals(1, shadowOf(service).globalActionsPerformed.size)
    }

    @Test fun `a leaked click that opens nothing never presses Back`() {
        addRule(labelRule())
        val leaked = node(sendBounds, id = "$target:id/send", desc = "Send", clickable = true)
        service.onAccessibilityEvent(event(AccessibilityEvent.TYPE_VIEW_CLICKED, source = leaked))
        waitFor(2500) { !curtainUp() }
        assertTrue(shadowOf(service).globalActionsPerformed.isEmpty())
    }

    @Test fun `a shield survives a scan that briefly misses its element`() {
        addRule(labelRule())
        showWindows(window(chatScreen(), screen, layer = 1))
        waitFor { shields().size == 1 }

        // Same app, but this frame the button is missing from the tree (redraw, node swap…).
        val blip = node(screen).add(node(Rect(0, 0, 1080, 200), id = "$target:id/toolbar"))
        showWindows(window(blip, screen, layer = 1))
        val until = System.currentTimeMillis() + 150
        while (System.currentTimeMillis() < until) {
            tick(); Thread.sleep(10)
            assertEquals("no hole during the blip", 1, shields().size)
        }
        // If it really is gone, the shield follows after the hold time.
        waitFor(3000) { shields().isEmpty() }
    }

    @Test fun `curtain stays while the new screen is still loading its content`() {
        addRule(labelRule())
        waitFor { app.container.rules.rules.value.isNotEmpty() }
        tick() // let the engine learn which apps are guarded
        val loading = node(screen) // window shown, content not there yet
        shadowOf(service).setWindows(listOf(window(loading, screen, layer = 1)))
        service.onAccessibilityEvent(event(AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED))
        assertTrue(curtainUp())
        // Real time passes but the clock stays inside the settle window: empty scans must not open it.
        repeat(8) { shadowOf(Looper.getMainLooper()).idle(); Thread.sleep(15) }
        assertTrue("first empty scan must not open the screen", curtainUp())
        // Content arrives → shield placed → curtain down.
        showWindows(window(chatScreen(), screen, layer = 1))
        waitFor { shields().size == 1 && !curtainUp() }
    }

    @Test fun `clicks on other elements are left alone`() {
        addRule(labelRule())
        val other = node(Rect(900, 40, 1060, 160), id = "$target:id/call", desc = "Call", clickable = true)
        service.onAccessibilityEvent(event(AccessibilityEvent.TYPE_VIEW_CLICKED, source = other))
        assertTrue(shadowOf(service).globalActionsPerformed.isEmpty())
    }

    @Test fun `safety net can be switched off per rule`() {
        addRule(labelRule().copy(undoLeaks = false))
        val leaked = node(sendBounds, id = "$target:id/send", desc = "Send", clickable = true)
        service.onAccessibilityEvent(event(AccessibilityEvent.TYPE_VIEW_CLICKED, source = leaked))
        assertTrue(shadowOf(service).globalActionsPerformed.isEmpty())
    }

    @Test fun `shield windows are pooled and reused instead of re-created`() {
        addRule(labelRule())
        showWindows(window(chatScreen(), screen, layer = 1))
        waitFor { shields().size == 1 }
        val first = shields().single()

        showWindows(window(chatScreen(pkg = "com.other.app"), screen, layer = 1))
        waitFor { shields().isEmpty() }
        assertTrue("window stays attached, parked off-screen", first in allShieldWindows())

        showWindows(window(chatScreen(), screen, layer = 1))
        waitFor { shields().size == 1 }
        assertTrue("same window brought back", shields().single() === first)
    }
}
