package com.genius.appguard.service.overlay

import android.content.Context
import android.os.Handler
import android.os.Looper
import android.util.Log
import android.view.View
import android.view.WindowManager
import androidx.compose.runtime.Composable
import androidx.compose.runtime.mutableStateOf
import androidx.compose.ui.platform.ComposeView
import androidx.compose.ui.platform.ViewCompositionStrategy
import com.genius.appguard.domain.geometry.IntRect
import com.genius.appguard.domain.model.OverlayStyle
import com.genius.appguard.service.picker.PickCapsule
import com.genius.appguard.service.picker.PickerOverlay
import com.genius.appguard.service.picker.PickerSession
import com.genius.appguard.ui.theme.AppGuardTheme

/** A shield the engine wants on screen right now. [key] is stable across scans so windows are moved, not re-created. */
data class ShieldSpec(
    val key: String,
    val ruleId: String,
    /** Window rectangle = the area that swallows touches (element + padding + invisible touch margin). */
    val rect: IntRect,
    val style: OverlayStyle,
    /** Where the visible mark is drawn, in screen coordinates (inside [rect]). Null = fill [rect]. */
    val visual: IntRect? = null,
    val packageName: String = "",
)

/**
 * Owns every window AppGuard adds on top of other apps. Main thread only.
 */
class OverlayController(
    private val context: Context,
    private val onShieldTouched: (ruleId: String, rect: IntRect) -> Unit,
) {
    private val wm = context.getSystemService(Context.WINDOW_SERVICE) as WindowManager
    private val main = Handler(Looper.getMainLooper())
    private val density = context.resources.displayMetrics.density

    private class Shield(val view: ShieldView, val params: WindowManager.LayoutParams, var spec: ShieldSpec)
    private val shields = LinkedHashMap<String, Shield>()

    /**
     * Windows already attached but parked off-screen. Re-using one is a single relayout,
     * noticeably faster than attaching a brand-new window (which must also draw its first
     * frame before it can receive touches).
     */
    private val parked = ArrayList<Shield>()

    /** Invisible full-screen blocker raised while the target app is switching screens. */
    private var curtain: Pair<View, WindowManager.LayoutParams>? = null

    private var capsule: ComposeWindow? = null
    private var picker: ComposeWindow? = null
    private val messages = ArrayList<ComposeWindow>()

    val hasShields: Boolean get() = shields.isNotEmpty()
    val isCapsuleShown: Boolean get() = capsule != null
    val isCurtainUp: Boolean get() = curtain?.second?.let { it.x != PARK } == true

    // ---------------------------------------------------------------- shields

    fun renderShields(specs: List<ShieldSpec>) {
        val wanted = specs.associateBy { it.key }
        val iterator = shields.entries.iterator()
        while (iterator.hasNext()) {
            val (key, shield) = iterator.next()
            if (key !in wanted) {
                iterator.remove()
                park(shield)
            }
        }
        for (spec in specs) {
            val existing = shields[spec.key]
            if (existing == null) {
                obtainShield(spec)?.let { shields[spec.key] = it }
            } else if (existing.spec != spec) {
                existing.spec = spec
                existing.view.style = spec.style
                existing.view.setVisual(spec.visual, spec.rect)
                place(existing, spec.rect)
            }
        }
    }

    /** Make sure [count] spare windows are attached and waiting, so the next shield appears instantly. */
    fun prewarm(count: Int) {
        while (parked.size < count.coerceAtMost(MAX_PARKED)) {
            val shield = newShield(ShieldSpec("", "", com.genius.appguard.domain.geometry.IntRect(PARK, PARK, PARK + 1, PARK + 1), OverlayStyle())) ?: return
            parked += shield
        }
    }

    private fun obtainShield(spec: ShieldSpec): Shield? {
        val reused = parked.removeLastOrNull()
        if (reused != null) {
            reused.spec = spec
            reused.view.style = spec.style
            reused.view.setVisual(spec.visual, spec.rect)
            reused.view.appear()
            place(reused, spec.rect)
            return reused
        }
        return newShield(spec)
    }

    private fun newShield(spec: ShieldSpec): Shield? {
        lateinit var shield: Shield
        val view = ShieldView(context) { onShieldTouched(shield.spec.ruleId, shield.spec.rect) }
        view.style = spec.style
        view.setVisual(spec.visual, spec.rect)
        val params = OverlayParams.absolute(spec.rect.left, spec.rect.top, spec.rect.width, spec.rect.height, title = "AppGuard:shield")
        shield = Shield(view, params, spec)
        return if (safeAdd(view, params)) shield else null
    }

    private fun place(shield: Shield, rect: com.genius.appguard.domain.geometry.IntRect) {
        val p = shield.params
        if (p.x != rect.left || p.y != rect.top || p.width != rect.width || p.height != rect.height) {
            p.x = rect.left; p.y = rect.top; p.width = rect.width; p.height = rect.height
            safeUpdate(shield.view, p)
        }
    }

    private fun park(shield: Shield) {
        if (parked.size >= MAX_PARKED) {
            safeRemove(shield.view)
            return
        }
        place(shield, com.genius.appguard.domain.geometry.IntRect(PARK, PARK, PARK + 1, PARK + 1))
        parked += shield
    }

    /**
     * Called synchronously from a scroll event: cover old *and* new position of every shield
     * inside the scrolled container until the exact scan lands. Never uncovers anything.
     */
    fun coverScroll(container: com.genius.appguard.domain.geometry.IntRect, dx: Int, dy: Int) {
        for (shield in shields.values) {
            val cover = com.genius.appguard.domain.geometry.ShieldGeometry.scrollCover(shield.spec.rect, container, dx, dy)
            if (cover != shield.spec.rect) {
                shield.spec = shield.spec.copy(rect = cover)
                place(shield, cover)
            }
        }
    }

    fun clearShields() {
        renderShields(emptyList())
    }

    // ---------------------------------------------------------------- curtain

    fun raiseCurtain(rect: com.genius.appguard.domain.geometry.IntRect) {
        val c = curtain ?: run {
            val view = object : View(context) {
                @android.annotation.SuppressLint("ClickableViewAccessibility")
                override fun onTouchEvent(event: android.view.MotionEvent) = true
            }
            val params = OverlayParams.absolute(PARK, PARK, 1, 1, title = "AppGuard:curtain")
            if (!safeAdd(view, params)) return
            (view to params).also { curtain = it }
        }
        val p = c.second
        p.x = rect.left; p.y = rect.top; p.width = rect.width; p.height = rect.height
        safeUpdate(c.first, p)
    }

    fun lowerCurtain() {
        val c = curtain ?: return
        if (c.second.x == PARK) return
        c.second.x = PARK; c.second.y = PARK; c.second.width = 1; c.second.height = 1
        safeUpdate(c.first, c.second)
    }

    // ---------------------------------------------------------------- message pill

    fun showMessage(text: String, near: IntRect, success: Boolean = false) {
        val screenH = context.resources.displayMetrics.heightPixels
        val pillH = (64 * density).toInt()
        val gap = (14 * density).toInt()
        val y = when {
            near.top - pillH - gap > (40 * density) -> near.top - pillH - gap
            else -> (near.bottom + gap).coerceAtMost(screenH - pillH)
        }
        val visible = mutableStateOf(false)
        val params = OverlayParams.absolute(0, y, WindowManager.LayoutParams.MATCH_PARENT, WindowManager.LayoutParams.WRAP_CONTENT, touchable = false, title = "AppGuard:message")
        lateinit var window: ComposeWindow
        window = ComposeWindow(params) { MessagePill(text, success, visible.value) }
        // Keep at most two bubbles on screen.
        while (messages.size >= 2) messages.removeAt(0).remove()
        if (!window.add()) return
        messages += window
        main.post { visible.value = true }
        main.postDelayed({ visible.value = false }, 1700)
        main.postDelayed({ if (messages.remove(window)) window.remove() }, 2000)
    }

    // ---------------------------------------------------------------- picker

    fun showCapsule(appLabel: String, onSelect: () -> Unit, onCancel: () -> Unit) {
        if (capsule != null) return
        val params = OverlayParams.absolute(0, (72 * density).toInt(), WindowManager.LayoutParams.WRAP_CONTENT, WindowManager.LayoutParams.WRAP_CONTENT, title = "AppGuard:capsule")
        params.gravity = android.view.Gravity.TOP or android.view.Gravity.CENTER_HORIZONTAL
        lateinit var window: ComposeWindow
        window = ComposeWindow(params) {
            PickCapsule(
                appLabel = appLabel,
                onSelect = onSelect,
                onCancel = onCancel,
                onDrag = { dy ->
                    val max = context.resources.displayMetrics.heightPixels - (120 * density).toInt()
                    params.y = (params.y + dy.toInt()).coerceIn(0, max)
                    safeUpdate(window.view, params)
                },
            )
        }
        if (window.add()) capsule = window
    }

    fun hideCapsule() {
        capsule?.remove()
        capsule = null
    }

    fun showPicker(session: PickerSession, onConfirm: (com.genius.appguard.domain.matching.NodeSnapshot) -> Unit, onCancel: () -> Unit) {
        hidePicker()
        val window = ComposeWindow(OverlayParams.fullScreen("AppGuard:picker")) {
            PickerOverlay(session, onConfirm = onConfirm, onCancel = onCancel)
        }
        if (window.add()) picker = window
    }

    fun hidePicker() {
        picker?.remove()
        picker = null
    }

    fun destroy() {
        clearShields()
        parked.forEach { safeRemove(it.view) }
        parked.clear()
        curtain?.let { safeRemove(it.first) }
        curtain = null
        hideCapsule()
        hidePicker()
        messages.forEach { it.remove() }
        messages.clear()
        main.removeCallbacksAndMessages(null)
    }

    // ---------------------------------------------------------------- plumbing

    private inner class ComposeWindow(val params: WindowManager.LayoutParams, content: @Composable () -> Unit) {
        private val owner = ComposeOverlayOwner()
        val view = ComposeView(context).apply {
            setViewCompositionStrategy(ViewCompositionStrategy.DisposeOnDetachedFromWindow)
            owner.attachTo(this)
            setContent { AppGuardTheme { content() } }
        }
        private var added = false

        fun add(): Boolean {
            added = safeAdd(view, params)
            return added
        }

        fun remove() {
            if (!added) return
            added = false
            safeRemove(view)
            owner.destroy()
        }
    }

    private fun safeAdd(view: View, params: WindowManager.LayoutParams): Boolean = try {
        wm.addView(view, params); true
    } catch (t: Throwable) {
        Log.e(TAG, "addView failed", t); false
    }

    private fun safeUpdate(view: View, params: WindowManager.LayoutParams) {
        // parent (the ViewRootImpl) is set synchronously by addView; isAttachedToWindow only after the first frame.
        if (view.parent == null) return
        try { wm.updateViewLayout(view, params) } catch (t: Throwable) { Log.w(TAG, "updateViewLayout failed", t) }
    }

    private fun safeRemove(view: View) {
        try { wm.removeViewImmediate(view) } catch (t: Throwable) { Log.w(TAG, "removeView failed", t) }
    }

    companion object {
        private const val TAG = "AppGuard/Overlay"
        /** Off-screen parking spot for idle windows. */
        const val PARK = -20_000
        private const val MAX_PARKED = 8
    }
}
