package app.hands.device

/** What the text-entry strategy needs from a focused field; implemented over AccessibilityNodeInfo on device. */
interface FieldOps {
    val isPassword: Boolean
    /** Re-reads the field; "" while a hint/placeholder is shown. */
    suspend fun currentText(): String
    suspend fun setText(s: String): Boolean
    suspend fun moveCursorToEnd()
    /** Puts [s] on the clipboard and performs ACTION_PASTE. */
    suspend fun paste(s: String): Boolean
}

/**
 * ACTION_SET_TEXT first; re-read the field and, when the content is not what we meant to write (rich
 * editors such as Samsung Notes keep only a prefix), restore the previous content and use clipboard
 * paste (in chunks), verifying again. Pure strategy, unit-tested with a fake field.
 */
object TextEntry {
    const val PASTE_CHUNK = 500

    class Result(val method: String, val verified: Boolean, val note: String? = null)

    private fun norm(s: String) = s.replace("\r\n", "\n").replace('\r', '\n')

    internal fun matches(actual: String, target: String, typed: String, password: Boolean): Boolean {
        if (password) return actual.length >= target.length
        val a = norm(actual); val t = norm(target)
        return a == t || (a.length >= t.length && a.contains(norm(typed)))
    }

    suspend fun enter(ops: FieldOps, text: String, clear: Boolean): Result {
        val existing = if (clear) "" else ops.currentText()
        val target = existing + text
        val setOk = ops.setText(target)
        if (setOk && matches(ops.currentText(), target, text, ops.isPassword)) return Result("set_text", true)

        // Fallback: put the field back to what it held, then paste at the end.
        ops.setText(existing)
        ops.moveCursorToEnd()
        var pasted = false
        for (chunk in text.chunked(PASTE_CHUNK)) {
            if (!ops.paste(chunk)) {
                if (!pasted && !setOk) throw DeviceException("The focused field rejected the text. Tap the field again and retry.")
                break
            }
            pasted = true
        }
        if (!pasted && !setOk) throw DeviceException("The focused field rejected the text. Tap the field again and retry.")
        val actual = ops.currentText()
        return if (matches(actual, target, text, ops.isPassword)) Result("paste", true)
        else Result("paste", false, "The text could not be verified in the field (it shows ${actual.length} of ${target.length} chars); take a screenshot to check.")
    }
}
