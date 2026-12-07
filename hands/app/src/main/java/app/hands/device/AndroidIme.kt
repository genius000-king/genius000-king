package app.hands.device

import android.accessibilityservice.AccessibilityService
import android.content.ComponentName
import android.content.Context
import android.os.Build
import android.provider.Settings
import android.view.inputmethod.InputMethodManager
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

/** [ImeAccess] over the real input method framework and the in-process [HandsKeyboard] singleton. */
class AndroidIme(private val service: AccessibilityService, private val awaitUi: suspend (Long) -> Unit) : ImeAccess {
    private val ctx: Context get() = service
    val id: String = ComponentName(service, HandsKeyboard::class.java).flattenToShortString()
    @Volatile private var previous: String? = null

    private fun currentId(): String? = Settings.Secure.getString(ctx.contentResolver, Settings.Secure.DEFAULT_INPUT_METHOD)

    override fun hasConnection(): Boolean {
        val k = HandsKeyboard.instance ?: return false
        return ImeIds.same(currentId(), id) && k.currentInputConnection != null
    }

    override fun isEnabled(): Boolean = isEnabled(ctx)
    override fun canSwitch(): Boolean = Build.VERSION.SDK_INT >= 33

    override suspend fun switchToHands(): Boolean {
        if (Build.VERSION.SDK_INT < 33) return false
        previous = currentId()?.takeUnless { ImeIds.same(it, id) }
        val ok = withContext(Dispatchers.Main) { runCatching { service.softKeyboardController.switchToInputMethod(id) }.getOrDefault(false) }
        if (!ok) return false
        return awaitCondition(1500, 40, android.os.SystemClock::elapsedRealtime, { awaitUi(it) }) { hasConnection() }
    }

    override suspend fun switchBack() {
        val p = previous ?: return
        previous = null
        if (Build.VERSION.SDK_INT >= 33) withContext(Dispatchers.Main) { runCatching { service.softKeyboardController.switchToInputMethod(p) } }
    }

    override suspend fun commit(text: String): Boolean = withContext(Dispatchers.Main) { HandsKeyboard.instance?.commit(text) == true }

    override suspend fun clearAll(): Boolean = withContext(Dispatchers.Main) { HandsKeyboard.instance?.clearAll() == true }

    suspend fun press(name: String): Boolean = withContext(Dispatchers.Main) { HandsKeyboard.instance?.press(name) == true }

    companion object {
        /** Is the Hands keyboard switched on in system settings? */
        fun isEnabled(ctx: Context): Boolean {
            val id = ComponentName(ctx, HandsKeyboard::class.java).flattenToShortString()
            val list = Settings.Secure.getString(ctx.contentResolver, Settings.Secure.ENABLED_INPUT_METHODS)
            if (ImeIds.containsEnabled(list, id)) return true
            val imm = ctx.getSystemService(Context.INPUT_METHOD_SERVICE) as InputMethodManager
            return imm.enabledInputMethodList.any { it.packageName == ctx.packageName && it.serviceName == HandsKeyboard::class.java.name }
        }
    }
}
