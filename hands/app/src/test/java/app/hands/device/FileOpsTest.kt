package app.hands.device

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Rule
import org.junit.Test
import org.junit.rules.TemporaryFolder
import java.io.File

class FileOpsTest {
    @get:Rule val tmp = TemporaryFolder()
    private lateinit var root: File
    private lateinit var ops: FileOps
    private val scanned = mutableListOf<String>()
    private var granted = true

    @Before fun setUp() {
        root = tmp.newFolder("sd")
        ops = FileOps(PathGuard(root), { granted }, { scanned += it }, { f -> ImageMeta(10, 20, "2024:01:01 10:00:00").takeIf { f.extension == "jpg" } }, { 1_700_000_000_000 })
        File(root, "DCIM").mkdirs()
        File(root, "DCIM/a.jpg").writeText("x")
        File(root, "DCIM/b.txt").writeText("hello")
        File(root, "DCIM/sub").mkdirs()
        File(root, "DCIM/sub/c.jpg").writeText("yy")
    }

    @Test fun listNonRecursive() {
        val l = ops.list("DCIM", false, null, 300)
        assertEquals(listOf("a.jpg", "b.txt", "sub"), l.entries.map { it.name })
        assertEquals(null, l.entries[0].imageWidth) // meta is only read with details=true
        assertEquals("/DCIM/a.jpg", l.entries[0].path)
    }

    @Test fun listWithDetailsReadsImageMeta() {
        val l = ops.list("DCIM", false, null, 300, details = true)
        assertEquals(10, l.entries[0].imageWidth)
        assertEquals("2024:01:01 10:00:00", l.entries[0].exifDate)
    }

    @Test fun listLimitUpTo10000() {
        assertEquals(FileOps.MAX_LIST, 10_000)
    }

    @Test fun infoStillReadsMeta() {
        assertEquals(10, ops.info("DCIM/a.jpg").imageWidth)
    }

    @Test fun listRecursiveWithPatternAndLimit() {
        assertEquals(listOf("a.jpg", "c.jpg"), ops.list("DCIM", true, "*.jpg", 300).entries.map { it.name }.sorted())
        val l = ops.list("DCIM", true, null, 2)
        assertEquals(2, l.entries.size); assertTrue(l.truncated)
    }

    @Test fun containsPatternWithoutWildcard() {
        assertEquals(listOf("b.txt"), ops.list("DCIM", false, "B.T", 10).entries.map { it.name })
    }

    @Test fun moveIntoDirectoryAndScan() {
        val r = ops.move(listOf(MoveItem("DCIM/a.jpg", "DCIM/sub")))
        assertEquals(1, r.okCount)
        assertTrue(File(root, "DCIM/sub/a.jpg").exists()); assertFalse(File(root, "DCIM/a.jpg").exists())
        assertTrue(scanned.isNotEmpty())
    }

    @Test fun moveRefusesOverwriteAndEscape() {
        val r = ops.move(listOf(MoveItem("DCIM/a.jpg", "DCIM/sub/c.jpg"), MoveItem("DCIM/b.txt", "../out.txt")))
        assertEquals(0, r.okCount); assertEquals(2, r.errorCount)
        assertTrue(File(root, "DCIM/a.jpg").exists())
    }

    @Test fun deleteGoesToTrashWithOriginalLayout() {
        val r = ops.delete(listOf("DCIM/sub"))
        assertEquals(1, r.okCount)
        assertFalse(File(root, "DCIM/sub").exists())
        val trashed = root.walkTopDown().filter { it.name == "c.jpg" }.single()
        assertTrue(trashed.path.contains(".hands-trash"))
        assertTrue(trashed.path.contains("DCIM/sub/c.jpg"))
    }

    @Test fun cannotDeleteRootOrTrash() {
        assertEquals(1, ops.delete(listOf("")).errorCount)
        ops.delete(listOf("DCIM/b.txt"))
        assertEquals(1, ops.delete(listOf(".hands-trash")).errorCount)
    }

    @Test fun copyAndMkdir() {
        ops.mkdir("New/Deep")
        assertTrue(File(root, "New/Deep").isDirectory)
        assertEquals(1, ops.copy(listOf(MoveItem("DCIM/b.txt", "New/Deep"))).okCount)
        assertTrue(File(root, "DCIM/b.txt").exists() && File(root, "New/Deep/b.txt").exists())
    }

    @Test fun permissionRequired() {
        granted = false
        val e = runCatching { ops.list("", false, null, 10) }.exceptionOrNull()
        assertTrue(e is DeviceException)
    }

    @Test fun listingHidesTrashFromRecursiveRoot() {
        ops.delete(listOf("DCIM/b.txt"))
        assertFalse(ops.list("", true, null, 500).entries.any { it.path.contains(".hands-trash") })
    }
}
