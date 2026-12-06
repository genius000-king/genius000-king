package app.hands.device

import android.accessibilityservice.AccessibilityService
import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.graphics.Rect
import android.os.Bundle
import android.os.Build
import android.view.accessibility.AccessibilityNodeInfo
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

/** Text entry via ACTION_SET_TEXT with a clipboard-paste fallback (SPEC §2.6). */
class TextInput(private val service: AccessibilityService) {

    class Target(val node: AccessibilityNodeInfo, val bounds: Rect)

    fun findFocusedInput(): Target? {
        val nodes = ArrayList<AccessibilityNodeInfo>()
        try { service.windows.forEach { w -> w.root?.findFocus(AccessibilityNodeInfo.FOCUS_INPUT)?.let { nodes += it } } } catch (_: Throwable) {}
        service.rootInActiveWindow?.findFocus(AccessibilityNodeInfo.FOCUS_INPUT)?.let { nodes += it }
        val n = nodes.firstOrNull { it.isEditable } ?: nodes.firstOrNull() ?: return null
        val r = Rect(); n.getBoundsInScreen(r)
        return Target(n, r)
    }

    suspend fun setClipboard(text: String) = withContext(Dispatchers.Main) {
        val cm = service.getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
        cm.setPrimaryClip(ClipData.newPlainText("hands", text))
    }

    private suspend fun clearClipboard() = withContext(Dispatchers.Main) {
        val cm = service.getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
        if (android.os.Build.VERSION.SDK_INT >= 28) cm.clearPrimaryClip() else cm.setPrimaryClip(ClipData.newPlainText("", ""))
    }

    /** Returns a short description of how the text was entered. */
    suspend fun type(text: String, clear: Boolean, submit: Boolean): Pair<String, Rect> {
        val t = findFocusedInput()
            ?: throw DeviceException("No text field is focused; tap one first")
        val node = t.node
        val existing = if (node.isShowingHintText) "" else node.text?.toString().orEmpty()
        val newText = if (clear) text else existing + text
        val args = Bundle().apply { putCharSequence(AccessibilityNodeInfo.ACTION_ARGUMENT_SET_TEXT_CHARSEQUENCE, newText) }
        var how = "set_text"
        var ok = node.isEditable && node.performAction(AccessibilityNodeInfo.ACTION_SET_TEXT, args)
        if (!ok) {
            how = "paste"
            setClipboard(text)
            if (clear && node.isEditable) {
                node.performAction(AccessibilityNodeInfo.ACTION_SET_TEXT, Bundle().apply {
                    putCharSequence(AccessibilityNodeInfo.ACTION_ARGUMENT_SET_TEXT_CHARSEQUENCE, "")
                })
            }
            ok = node.performAction(AccessibilityNodeInfo.ACTION_PASTE)
            clearClipboard() // do not leave typed secrets (passwords, OTPs) on the clipboard
        }
        if (!ok) throw DeviceException("The focused field rejected the text. Tap the field again and retry.")
        if (submit) {
            kotlinx.coroutines.delay(120)
            submitIme()
        }
        return how to t.bounds
    }

    fun submitIme(): Boolean {
        val n = findFocusedInput()?.node ?: return false
        return if (Build.VERSION.SDK_INT >= 30) n.performAction(AccessibilityNodeInfo.AccessibilityAction.ACTION_IME_ENTER.id) else false
    }

    /** Removes the last character of the focused field. */
    fun backspace(): Boolean {
        val n = findFocusedInput()?.node ?: return false
        val cur = if (n.isShowingHintText) "" else n.text?.toString().orEmpty()
        if (cur.isEmpty()) return true
        val args = Bundle().apply { putCharSequence(AccessibilityNodeInfo.ACTION_ARGUMENT_SET_TEXT_CHARSEQUENCE, cur.dropLast(1)) }
        return n.performAction(AccessibilityNodeInfo.ACTION_SET_TEXT, args)
    }
}
