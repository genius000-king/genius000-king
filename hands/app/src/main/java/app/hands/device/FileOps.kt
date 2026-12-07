package app.hands.device

import java.io.File
import java.nio.file.Files
import java.nio.file.StandardCopyOption
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

data class ImageMeta(val width: Int, val height: Int, val exifDate: String?)

/**
 * File tools (SPEC §2.9) on plain java.io so they are unit-testable. Android specifics
 * (permission check, media scanner, bitmap bounds) are injected.
 */
class FileOps(
    private val guard: PathGuard,
    private val hasPermission: () -> Boolean = { true },
    private val scan: (List<String>) -> Unit = {},
    private val imageMeta: (File) -> ImageMeta? = { null },
    private val now: () -> Long = System::currentTimeMillis,
) {
    private val trashRoot get() = File(guard.root, TRASH_DIR)

    private fun need() {
        if (!hasPermission()) throw DeviceException(
            "All-files access is not granted. Ask the user to open Hands and grant \"All files access\" (optional permission).",
        )
    }

    private fun entry(f: File, withMeta: Boolean): FileEntry {
        val isDir = f.isDirectory
        var meta: ImageMeta? = null
        if (withMeta && !isDir && IMAGE_EXT.contains(f.extension.lowercase())) meta = runCatching { imageMeta(f) }.getOrNull()
        return FileEntry(guard.relative(f), f.name, isDir, if (isDir) 0 else f.length(), f.lastModified(), meta?.width, meta?.height, meta?.exifDate)
    }

    fun list(path: String, recursive: Boolean, pattern: String?, limit: Int, details: Boolean = false): FileListing {
        need()
        val dir = guard.resolve(path)
        if (!dir.exists()) throw DeviceException("Not found: ${guard.relative(dir)}")
        if (!dir.isDirectory) return FileListing(listOf(entry(dir, details)), false)
        val matcher = pattern?.takeIf { it.isNotBlank() }?.let { globMatcher(it) }
        val cap = limit.coerceIn(1, MAX_LIST)
        val out = ArrayList<FileEntry>()
        var truncated = false
        val seq: Sequence<File> = if (recursive) dir.walkTopDown().onEnter { it.name != TRASH_DIR || it.parentFile != guard.root }.drop(1) else (dir.listFiles()?.sortedBy { it.name.lowercase() }?.asSequence() ?: emptySequence())
        for (f in seq) {
            if (matcher != null && !matcher(f.name)) continue
            if (out.size >= cap) { truncated = true; break }
            out += entry(f, details)
        }
        return FileListing(out, truncated)
    }

    fun info(path: String): FileEntry {
        need()
        val f = guard.resolve(path)
        if (!f.exists()) throw DeviceException("Not found: ${guard.relative(f)}")
        return entry(f, true)
    }

    fun mkdir(path: String): String {
        need()
        val f = guard.resolve(path)
        if (f.isDirectory) return "Already exists: ${guard.relative(f)}"
        if (!f.mkdirs()) throw DeviceException("Could not create ${guard.relative(f)}")
        scan(listOf(f.path))
        return "Created ${guard.relative(f)}"
    }

    fun move(items: List<MoveItem>): BatchResult = batch(items) { from, to ->
        if (guard.isRoot(from)) error("refusing to move storage root")
        val target = destination(from, to)
        if (target.canonicalPath == from.canonicalPath) error("source and destination are the same")
        if (from.isDirectory && target.canonicalPath.startsWith(from.canonicalPath + File.separator)) error("cannot move a folder into itself")
        if (target.exists()) error("destination exists: ${guard.relative(target)}")
        target.parentFile?.mkdirs()
        try {
            Files.move(from.toPath(), target.toPath())
        } catch (_: Exception) {
            from.copyRecursively(target, overwrite = false)
            if (!from.deleteRecursively()) error("copied but could not remove the original")
        }
        scan(listOf(from.path, target.path))
        "moved ${guard.relative(from)} → ${guard.relative(target)}"
    }

    fun copy(items: List<MoveItem>): BatchResult = batch(items) { from, to ->
        val target = destination(from, to)
        if (target.exists()) error("destination exists: ${guard.relative(target)}")
        if (from.isDirectory && target.canonicalPath.startsWith(from.canonicalPath + File.separator)) error("cannot copy a folder into itself")
        target.parentFile?.mkdirs()
        if (from.isDirectory) from.copyRecursively(target, overwrite = false)
        else Files.copy(from.toPath(), target.toPath(), StandardCopyOption.COPY_ATTRIBUTES)
        scan(listOf(target.path))
        "copied ${guard.relative(from)} → ${guard.relative(target)}"
    }

    /** Moves to `.hands-trash/<timestamp>/<original relative path>` so a delete is reversible. */
    fun delete(paths: List<String>): BatchResult {
        val stamp = SimpleDateFormat("yyyyMMdd-HHmmss", Locale.US).format(Date(now()))
        return batch(paths.map { MoveItem(it, "") }) { from, _ ->
            if (guard.isRoot(from)) error("refusing to delete storage root")
            if (from.canonicalPath == trashRoot.canonicalPath || from.canonicalPath.startsWith(trashRoot.canonicalPath + File.separator)) {
                error("already in trash")
            }
            val rel = from.canonicalFile.relativeTo(guard.root).path
            var target = File(File(trashRoot, stamp), rel)
            var n = 1
            while (target.exists()) { target = File(File(trashRoot, stamp), "$rel.${n++}") }
            target.parentFile?.mkdirs()
            try {
                Files.move(from.toPath(), target.toPath())
            } catch (_: Exception) {
                from.copyRecursively(target, overwrite = false)
                if (!from.deleteRecursively()) error("could not remove the original")
            }
            scan(listOf(from.path))
            "moved to trash (reversible): ${guard.relative(from)} → ${guard.relative(target)}"
        }
    }

    private fun destination(from: File, to: File): File =
        if (to.isDirectory) File(to, from.name) else to

    private inline fun batch(items: List<MoveItem>, op: (File, File) -> String): BatchResult {
        need()
        var ok = 0
        var bad = 0
        val lines = ArrayList<String>()
        for (it in items) {
            try {
                val from = guard.resolve(it.from)
                if (!from.exists()) error("not found: ${it.from}")
                val to = if (it.to.isEmpty()) from else guard.resolve(it.to)
                lines += "ok: " + op(from, to)
                ok++
            } catch (e: Exception) {
                bad++
                lines += "error: ${it.from}: ${e.message}"
            }
        }
        return BatchResult(lines, ok, bad)
    }

    companion object {
        const val TRASH_DIR = ".hands-trash"
        const val MAX_LIST = 10_000
        val IMAGE_EXT = setOf("jpg", "jpeg", "png", "webp", "gif", "bmp", "heic", "heif")

        /** Glob with * and ?; without wildcards it is a case-insensitive "contains". */
        fun globMatcher(pattern: String): (String) -> Boolean {
            if (!pattern.contains('*') && !pattern.contains('?')) {
                val p = pattern.lowercase()
                return { it.lowercase().contains(p) }
            }
            val sb = StringBuilder()
            for (ch in pattern) when (ch) {
                '*' -> sb.append(".*")
                '?' -> sb.append('.')
                else -> sb.append(Regex.escape(ch.toString()))
            }
            val re = Regex(sb.toString(), RegexOption.IGNORE_CASE)
            return { re.matches(it) }
        }
    }
}
