package app.hands.device

import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.inputmethodservice.InputMethodService
import android.view.Gravity
import android.view.KeyEvent
import android.view.View
import android.view.inputmethod.EditorInfo
import android.view.inputmethod.InputMethodManager
import android.widget.LinearLayout
import android.widget.TextView
import app.hands.R

/**
 * Minimal input method used only so the AI can type instantly: text goes to the focused field through the
 * InputConnection (commitText), which also works in rich/canvas editors where ACTION_SET_TEXT is ignored.
 * The UI is one slim dark bar; the accessibility engine reaches this service through [instance].
 */
class HandsKeyboard : InputMethodService() {

    override fun onCreate() {
        super.onCreate()
        instance = this
    }

    override fun onDestroy() {
        if (instance === this) instance = null
        super.onDestroy()
    }

    override fun onEvaluateFullscreenMode(): Boolean = false

    override fun onCreateInputView(): View {
        val d = resources.displayMetrics.density
        fun dp(v: Int) = (v * d).toInt()
        val bar = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setPadding(dp(18), 0, dp(10), 0)
            background = GradientDrawable().apply { setColor(Color.parseColor("#F00D0D0E")); setStroke(dp(1), Color.parseColor("#24FFFFFF")) }
            minimumHeight = dp(52)
        }
        val label = TextView(this).apply {
            text = getString(R.string.kbd_bar_text)
            setTextColor(Color.parseColor("#EDEDE8"))
            textSize = 15f
            typeface = Typeface.DEFAULT_BOLD
        }
        bar.addView(label, LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f))
        val switch = TextView(this).apply {
            text = getString(R.string.kbd_switch)
            setTextColor(Color.parseColor("#EDEDE8"))
            textSize = 13f
            gravity = Gravity.CENTER
            setPadding(dp(14), dp(8), dp(14), dp(8))
            background = GradientDrawable().apply { cornerRadius = dp(20).toFloat(); setStroke(dp(1), Color.parseColor("#3DFFFFFF")) }
            setOnClickListener { switchAway() }
        }
        bar.addView(switch, LinearLayout.LayoutParams(LinearLayout.LayoutParams.WRAP_CONTENT, LinearLayout.LayoutParams.WRAP_CONTENT))
        return bar
    }

    private fun switchAway() {
        val ok = runCatching { switchToPreviousInputMethod() }.getOrDefault(false)
        if (!ok) (getSystemService(INPUT_METHOD_SERVICE) as InputMethodManager).showInputMethodPicker()
    }

    // ---- called by the accessibility engine (main thread)

    fun commit(text: String): Boolean {
        val ic = currentInputConnection ?: return false
        ic.beginBatchEdit()
        val ok = ic.commitText(text, 1)
        ic.endBatchEdit()
        return ok
    }

    fun clearAll(): Boolean {
        val ic = currentInputConnection ?: return false
        val selected = ic.performContextMenuAction(android.R.id.selectAll)
        if (selected) return ic.commitText("", 1)
        // no select-all support: delete around the cursor
        ic.deleteSurroundingText(1_000_000, 1_000_000)
        return true
    }

    fun press(name: String): Boolean {
        val ic = currentInputConnection ?: return false
        val k = ImeKeys.normalize(name)
        if (k == "select_all") return ic.performContextMenuAction(android.R.id.selectAll) || sendKey(ic, KeyEvent.KEYCODE_A, KeyEvent.META_CTRL_ON)
        if (k == "enter") {
            val action = (currentInputEditorInfo?.imeOptions ?: 0) and EditorInfo.IME_MASK_ACTION
            val noEnterAction = (currentInputEditorInfo?.imeOptions ?: 0) and EditorInfo.IME_FLAG_NO_ENTER_ACTION != 0
            if (!noEnterAction && action != EditorInfo.IME_ACTION_NONE && action != EditorInfo.IME_ACTION_UNSPECIFIED) return ic.performEditorAction(action)
        }
        val code = ImeKeys.code(k) ?: return false
        return sendKey(ic, code, 0)
    }

    private fun sendKey(ic: android.view.inputmethod.InputConnection, code: Int, meta: Int): Boolean {
        val t = android.os.SystemClock.uptimeMillis()
        val down = ic.sendKeyEvent(KeyEvent(t, t, KeyEvent.ACTION_DOWN, code, 0, meta))
        val up = ic.sendKeyEvent(KeyEvent(t, t, KeyEvent.ACTION_UP, code, 0, meta))
        return down && up
    }

    companion object {
        @Volatile var instance: HandsKeyboard? = null
    }
}
