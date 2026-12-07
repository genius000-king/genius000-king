package com.genius.appguard.service.scan

import android.accessibilityservice.AccessibilityService
import android.graphics.Rect
import android.os.Build
import android.view.accessibility.AccessibilityNodeInfo
import android.view.accessibility.AccessibilityWindowInfo
import com.genius.appguard.domain.geometry.IntRect
import com.genius.appguard.domain.matching.NodeSnapshot

/** One app window found on screen together with what covers it. */
data class AppWindowScan(
    val packageName: String,
    val bounds: IntRect,
    /** Rectangles of windows stacked above this one (keyboard, shade, dialogs, PiP…). */
    val occluders: List<IntRect>,
    val nodes: List<NodeSnapshot>,
)

data class ScreenScan(val windows: List<AppWindowScan>) {
    val foregroundPackages: Set<String> get() = windows.mapTo(HashSet()) { it.packageName }
}

sealed interface ScanMode {
    /** Ask the system to search by resource id: far cheaper than walking the tree. */
    data class ByIds(val ids: Set<String>) : ScanMode
    /** Walk the whole tree (needed for label/structure rules and for the picker). */
    data object FullTree : ScanMode
}

/**
 * Reads the live accessibility tree of the windows that matter.
 * Safe to call from a background thread: every call is a synchronous IPC to the system.
 */
class ScreenScanner(private val service: AccessibilityService) {

    fun scan(targets: Map<String, ScanMode>): ScreenScan {
        if (targets.isEmpty()) return ScreenScan(emptyList())
        val windows: List<AccessibilityWindowInfo> = try {
            service.windows
        } catch (t: Throwable) {
            emptyList()
        }
        val infos = windows.map { w ->
            val r = Rect().also { w.getBoundsInScreen(it) }
            Triple(w, w.layer, r.toIntRect())
        }
        val result = ArrayList<AppWindowScan>()
        for ((index, entry) in infos.withIndex()) {
            val (window, layer, bounds) = entry
            if (window.type != AccessibilityWindowInfo.TYPE_APPLICATION) continue
            val root = try { window.root } catch (t: Throwable) { null } ?: continue
            val pkg = root.packageName?.toString() ?: continue
            val mode = targets[pkg] ?: continue
            val occluders = infos.filter { (w, l, b) ->
                l > layer && w.type != AccessibilityWindowInfo.TYPE_ACCESSIBILITY_OVERLAY && b.intersects(bounds)
            }.map { it.third }
            val nodes = when (mode) {
                is ScanMode.ByIds -> byIds(root, mode.ids, pkg, index)
                ScanMode.FullTree -> fullTree(root, pkg, index)
            }
            result += AppWindowScan(pkg, bounds, occluders, nodes)
        }
        return ScreenScan(result)
    }

    private fun byIds(root: AccessibilityNodeInfo, ids: Set<String>, pkg: String, windowIndex: Int): List<NodeSnapshot> {
        val out = ArrayList<NodeSnapshot>()
        for (id in ids) {
            val found = try { root.findAccessibilityNodeInfosByViewId(id) } catch (t: Throwable) { emptyList() }
            for (node in found) {
                if (node.isVisibleToUser) out += node.snapshot(emptyList(), pkg, windowIndex)
            }
        }
        return out
    }

    private fun fullTree(root: AccessibilityNodeInfo, pkg: String, windowIndex: Int): List<NodeSnapshot> {
        val out = ArrayList<NodeSnapshot>(256)
        val stack = ArrayDeque<Pair<AccessibilityNodeInfo, List<Int>>>()
        stack.addLast(root to emptyList())
        while (stack.isNotEmpty() && out.size < MAX_NODES) {
            val (node, path) = stack.removeLast()
            if (!node.isVisibleToUser) continue
            out += node.snapshot(path, pkg, windowIndex)
            if (path.size >= MAX_DEPTH) continue
            for (i in node.childCount - 1 downTo 0) {
                val child = try { node.getChild(i) } catch (t: Throwable) { null } ?: continue
                stack.addLast(child to path + i)
            }
        }
        return out
    }

    /** Snapshot of a single node, e.g. the source of a click event. */
    fun snapshotOf(node: AccessibilityNodeInfo): NodeSnapshot =
        node.snapshot(emptyList(), node.packageName?.toString() ?: "", 0)

    private fun AccessibilityNodeInfo.snapshot(path: List<Int>, pkg: String, windowIndex: Int): NodeSnapshot {
        val r = Rect().also { getBoundsInScreen(it) }
        return NodeSnapshot(
            bounds = r.toIntRect(),
            viewId = viewIdResourceName,
            className = className?.toString(),
            // Typed text changes all the time; it must never become part of an identity.
            text = if (isEditable || isPassword) null else text?.toString(),
            contentDescription = contentDescription?.toString(),
            clickable = isClickable,
            longClickable = isLongClickable,
            indexPath = path,
            packageName = pkg,
            windowIndex = windowIndex,
        )
    }

    private fun Rect.toIntRect() = IntRect(left, top, right, bottom)

    companion object {
        private const val MAX_NODES = 4000
        private const val MAX_DEPTH = 96
        @Suppress("unused") private val SDK = Build.VERSION.SDK_INT
    }
}
