package app.hands.device

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.rules.TemporaryFolder
import java.io.File

class PathGuardTest {
    @get:Rule val tmp = TemporaryFolder()

    private fun guard(): PathGuard = PathGuard(tmp.newFolder("storage"))

    @Test fun relativeResolvesUnderRoot() {
        val g = guard()
        assertEquals(File(g.root, "DCIM/Camera"), g.resolve("DCIM/Camera"))
        assertEquals(File(g.root, "DCIM"), g.resolve("/DCIM"))
    }

    @Test fun emptyIsRoot() { val g = guard(); assertEquals(g.root, g.resolve("")) }

    @Test fun aliasesMapToRoot() {
        val g = guard()
        assertEquals(File(g.root, "Download"), g.resolve("/sdcard/Download"))
        assertEquals(File(g.root, "Pictures"), g.resolve("/storage/emulated/0/Pictures"))
        assertEquals(g.root, g.resolve("/sdcard"))
    }

    @Test fun absoluteUnderRootAccepted() {
        val g = guard()
        assertEquals(File(g.root, "a/b"), g.resolve(g.root.path + "/a/b"))
    }

    @Test(expected = PathGuard.Escape::class) fun dotDotEscapeRejected() { guard().resolve("../secret") }
    @Test(expected = PathGuard.Escape::class) fun nestedDotDotEscapeRejected() { guard().resolve("a/../../etc/passwd") }
    @Test(expected = PathGuard.Escape::class) fun siblingPrefixRejected() {
        // /tmp/xxx/storage-evil must not pass a startsWith("/tmp/xxx/storage") check
        val g = guard()
        File(g.root.parentFile, "storage-evil").mkdirs()
        g.resolve("../storage-evil/x")
    }

    @Test fun dotDotInsideStaysOk() {
        val g = guard()
        assertEquals(File(g.root, "b"), g.resolve("a/../b"))
    }

    @Test fun symlinkEscapeRejected() {
        val g = guard()
        val outside = tmp.newFolder("outside")
        val link = File(g.root, "link")
        try {
            java.nio.file.Files.createSymbolicLink(link.toPath(), outside.toPath())
        } catch (_: Exception) { return }
        val r = runCatching { g.resolve("link/file.txt") }
        assertTrue(r.exceptionOrNull() is PathGuard.Escape)
    }

    @Test fun relativeDisplay() {
        val g = guard()
        assertEquals("/", g.relative(g.root))
        assertEquals("/DCIM/x.jpg", g.relative(File(g.root, "DCIM/x.jpg")))
    }
}
