package app.hands.device

import android.view.KeyEvent

/** The Hands input method as seen by the typing strategy; implemented on device by [AndroidIme]. */
interface ImeAccess {
    /** Hands keyboard is the current IME and has an InputConnection right now. */
    fun hasConnection(): Boolean
    fun isEnabled(): Boolean
    fun canSwitch(): Boolean
    /** Switches to the Hands keyboard and waits for its InputConnection; true when ready. */
    suspend fun switchToHands(): Boolean
    suspend fun switchBack()
    suspend fun commit(text: String): Boolean
    suspend fun clearAll(): Boolean
}

object ImeKeys {
    private val aliases = mapOf("arrow_left" to "left", "arrow_right" to "right", "arrow_up" to "up", "arrow_down" to "down", "esc" to "escape", "del" to "backspace", "forward_delete" to "delete", "return" to "enter")
    private val codes = mapOf(
        "enter" to KeyEvent.KEYCODE_ENTER, "tab" to KeyEvent.KEYCODE_TAB, "backspace" to KeyEvent.KEYCODE_DEL,
        "delete" to KeyEvent.KEYCODE_FORWARD_DEL, "left" to KeyEvent.KEYCODE_DPAD_LEFT, "right" to KeyEvent.KEYCODE_DPAD_RIGHT,
        "up" to KeyEvent.KEYCODE_DPAD_UP, "down" to KeyEvent.KEYCODE_DPAD_DOWN, "escape" to KeyEvent.KEYCODE_ESCAPE,
    )
    private val extra = setOf("select_all")

    fun normalize(name: String): String {
        val k = name.lowercase().trim().replace(' ', '_').replace('-', '_')
        return aliases[k] ?: k
    }

    fun isImeKey(name: String): Boolean = normalize(name).let { it in codes || it in extra }

    /** KeyEvent code, or null for names that are not plain keys (select_all, global actions). */
    fun code(name: String): Int? = codes[normalize(name)]

    val names: List<String> get() = codes.keys.toList() + extra
}

object ImeIds {
    private fun norm(id: String?): String? {
        val s = id?.trim().orEmpty()
        val slash = s.indexOf('/')
        if (slash <= 0 || slash == s.length - 1) return null
        val pkg = s.substring(0, slash); val cls = s.substring(slash + 1)
        return pkg + "/" + if (cls.startsWith(".")) pkg + cls else cls
    }

    fun same(a: String?, b: String?): Boolean { val x = norm(a); return x != null && x == norm(b) }

    fun containsEnabled(enabledList: String?, id: String): Boolean = enabledList?.split(':')?.any { same(it, id) } == true
}

/**
 * Typing strategy, in order: Hands keyboard commitText (instant, works in rich/canvas editors) → switch to it
 * and back (API 33+) → ACTION_SET_TEXT with verification → clipboard paste (last resort, reported as such).
 */
object TextTyper {
    const val COMMIT_CHUNK = 4000

    suspend fun type(ime: ImeAccess?, field: FieldOps, text: String, clear: Boolean, keepHands: Boolean): TextEntry.Result {
        if (ime != null) {
            var switched = false
            if (!ime.hasConnection() && ime.isEnabled() && ime.canSwitch()) switched = ime.switchToHands()
            if (ime.hasConnection()) {
                val res = commitVia(ime, field, text, clear)
                if (switched && !keepHands) ime.switchBack()
                if (res != null) return res
            } else if (switched && !keepHands) ime.switchBack()
        }
        val r = TextEntry.enter(field, text, clear)
        return if (r.method == "paste") {
            val note = "Used clipboard paste as a last resort; enable the Hands keyboard (Settings) for instant typing."
            TextEntry.Result("paste", r.verified, listOfNotNull(r.note, note).joinToString(" "))
        } else r
    }

    /** Null = the keyboard refused the first chunk (caller falls back). Never re-types after a partial success. */
    private suspend fun commitVia(ime: ImeAccess, field: FieldOps, text: String, clear: Boolean): TextEntry.Result? {
        val before = if (clear) "" else runCatching { field.currentText() }.getOrDefault("")
        if (clear) ime.clearAll()
        var first = true
        for (chunk in text.chunked(COMMIT_CHUNK)) {
            if (!ime.commit(chunk)) {
                if (first) return null
                return TextEntry.Result("hands_keyboard", false, "The Hands keyboard stopped accepting text part-way; take a screenshot to check.")
            }
            first = false
        }
        val actual = runCatching { field.currentText() }.getOrDefault("")
        val ok = if (field.isPassword) actual.length >= before.length + text.length
        else actual.replace("\r\n", "\n").contains(text.replace("\r\n", "\n"))
        return if (ok) TextEntry.Result("hands_keyboard", true)
        else TextEntry.Result("hands_keyboard", false, "Typed through the Hands keyboard but the field could not be read back (rich or canvas editors often hide their text); take a screenshot to check.")
    }
}
