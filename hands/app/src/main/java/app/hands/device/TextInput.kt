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
import kotlinx.coroutines.delay
import kotlinx.coroutines.withContext

/** Text entry via ACTION_SET_TEXT with a clipboard-paste fallback (SPEC §2.6). */
class TextInput(private val service: HandsAccessibilityService, private val keepHands: () -> Boolean = { false }) {
    val ime = AndroidIme(service) { service.awaitEvent(it) }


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

    private inner class NodeField(val node: AccessibilityNodeInfo) : FieldOps {
        override val isPassword: Boolean get() = node.isPassword

        override suspend fun currentText(): String {
            runCatching { node.refresh() }
            return if (node.isShowingHintText) "" else node.text?.toString().orEmpty()
        }

        override suspend fun setText(s: String): Boolean {
            val args = Bundle().apply { putCharSequence(AccessibilityNodeInfo.ACTION_ARGUMENT_SET_TEXT_CHARSEQUENCE, s) }
            val ok = node.isEditable && node.performAction(AccessibilityNodeInfo.ACTION_SET_TEXT, args)
            delay(60) // rich editors apply the change asynchronously
            return ok
        }

        override suspend fun moveCursorToEnd() {
            val n = currentText().length
            val args = Bundle().apply {
                putInt(AccessibilityNodeInfo.ACTION_ARGUMENT_SELECTION_START_INT, n)
                putInt(AccessibilityNodeInfo.ACTION_ARGUMENT_SELECTION_END_INT, n)
            }
            node.performAction(AccessibilityNodeInfo.ACTION_SET_SELECTION, args)
        }

        override suspend fun paste(s: String): Boolean {
            setClipboard(s)
            val ok = node.performAction(AccessibilityNodeInfo.ACTION_PASTE)
            delay(80)
            clearClipboard() // do not leave typed secrets (passwords, OTPs) on the clipboard
            return ok
        }
    }

    class Typed(val result: TextEntry.Result, val bounds: Rect)

    /** Enters text: Hands keyboard commit → set_text → paste (last resort), see [TextTyper]. */
    suspend fun type(text: String, clear: Boolean, submit: Boolean): Typed {
        val t = findFocusedInput()
            ?: throw DeviceException("No text field is focused; tap one first")
        val result = TextTyper.type(ime, NodeField(t.node), text, clear, keepHands())
        if (submit) {
            if (ime.hasConnection() && ime.press("enter")) Unit else { delay(60); submitIme() }
        }
        return Typed(result, t.bounds)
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
