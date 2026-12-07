package app.hands.device

/** One accessibility window reduced to what the foreground decision needs. [rootPkg] is null when the root is unavailable. */
data class WinInfo(val type: Int, val layer: Int, val isActive: Boolean, val isFocused: Boolean, val rootPkg: String?)

/**
 * Which app owns the screen: the focused (else active, else top-most) TYPE_APPLICATION window, skipping
 * system UI and edge panels; falls back to the package of the last TYPE_WINDOW_STATE_CHANGED event.
 */
object ForegroundResolver {
    const val TYPE_APPLICATION = 1 // AccessibilityWindowInfo.TYPE_APPLICATION

    private val IGNORED = setOf(
        "com.android.systemui",
        "android",
        "com.samsung.android.app.cocktailbarservice", // Samsung edge panel
        "com.samsung.android.app.taskedge",
        "com.samsung.systemui.navigation",
    )

    fun isIgnored(pkg: String?): Boolean = pkg == null || pkg in IGNORED

    fun resolve(windows: List<WinInfo>, lastStatePkg: String?): String? {
        val apps = windows.filter { it.type == TYPE_APPLICATION && !isIgnored(it.rootPkg) }
        val best = apps.firstOrNull { it.isFocused } ?: apps.firstOrNull { it.isActive } ?: apps.maxByOrNull { it.layer }
        return best?.rootPkg ?: lastStatePkg?.takeUnless { isIgnored(it) }
    }
}
