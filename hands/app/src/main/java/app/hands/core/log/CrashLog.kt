package app.hands.core.log

import android.content.Context
import android.os.Build
import java.io.File

/**
 * Saves the stack trace of any uncaught crash to a private file so the next launch can show it
 * (we have no logcat on users' phones). The previous handler still runs, so Android behaves as usual.
 */
object CrashLog {
    private const val NAME = "last_crash.txt"

    fun install(ctx: Context, version: String) {
        val file = File(ctx.filesDir, NAME)
        val previous = Thread.getDefaultUncaughtExceptionHandler()
        Thread.setDefaultUncaughtExceptionHandler { thread, error ->
            runCatching {
                file.writeText(buildString {
                    append("Hands ").append(version)
                    append(" | Android ").append(Build.VERSION.RELEASE).append(" (API ").append(Build.VERSION.SDK_INT).append(")")
                    append(" | ").append(Build.MANUFACTURER).append(' ').append(Build.MODEL).append('\n')
                    append("thread: ").append(thread.name).append('\n')
                    append(error.stackTraceToString().take(12_000))
                })
            }
            previous?.uncaughtException(thread, error)
        }
    }

    /** Returns the saved report once and deletes it. */
    fun take(ctx: Context): String? {
        val file = File(ctx.filesDir, NAME)
        if (!file.exists()) return null
        return runCatching { file.readText() }.getOrNull().also { file.delete() }
    }
}
