package app.hands.device

import java.io.File

/** Canonicalises tool-supplied paths and refuses anything that escapes the storage root (SPEC §2.9). */
class PathGuard(root: File) {
    val root: File = root.canonicalFile
    private val rootPath = this.root.path

    class Escape(message: String) : IllegalArgumentException(message)

    /**
     * Accepts: absolute path under root, "/sdcard/..." or "/storage/emulated/0/..." aliases,
     * or a path relative to root. Throws [Escape] when the canonical result leaves root.
     */
    fun resolve(input: String): File {
        var p = input.trim()
        if (p.isEmpty()) return root
        for (alias in ALIASES) {
            if (p == alias || p.startsWith("$alias/")) { p = p.removePrefix(alias); break }
        }
        val f = if (p.startsWith(rootPath)) File(p) else File(root, p.trimStart('/'))
        val c = f.canonicalFile
        if (!isInside(c)) throw Escape("Path is outside shared storage: $input")
        return c
    }

    fun isInside(c: File): Boolean = c.path == rootPath || c.path.startsWith(rootPath + File.separator)

    fun isRoot(f: File) = f.canonicalPath == rootPath

    fun relative(f: File): String = if (isRoot(f)) "/" else "/" + f.canonicalFile.relativeTo(root).path

    companion object {
        private val ALIASES = listOf("/sdcard", "/storage/emulated/0", "/storage/self/primary")
    }
}
