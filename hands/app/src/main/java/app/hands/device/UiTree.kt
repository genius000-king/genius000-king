package app.hands.device

import android.accessibilityservice.AccessibilityService
import android.graphics.Rect
import android.os.Build
import android.view.accessibility.AccessibilityNodeInfo

/** Walks all interactive windows (not only the active one) into [UiNodeData] in image space (SPEC §2.5). */
class UiTree(private val service: AccessibilityService) {
    class Snapshot(val nodes: List<UiNodeData>, val truncated: Boolean)

    fun snapshot(mapper: CoordMapper, includeAll: Boolean, limit: Int = UiTreeFormatter.MAX_NODES): Snapshot =
        walkAll(mapper, limit) { includeAll || it.isInteresting() }

    fun find(mapper: CoordMapper, query: String, max: Int = 50): List<UiNodeData> {
        val q = query.trim().lowercase()
        if (q.isEmpty()) return emptyList()
        val res = walkAll(mapper, 5000) { n ->
            (n.text?.toString()?.lowercase()?.contains(q) == true) ||
                (n.contentDescription?.toString()?.lowercase()?.contains(q) == true) ||
                (n.viewIdResourceName?.lowercase()?.contains(q) == true)
        }
        return res.nodes.take(max).mapIndexed { i, n -> n.copy(index = i) }
    }

    private fun AccessibilityNodeInfo.isInteresting() =
        !text.isNullOrEmpty() || !contentDescription.isNullOrEmpty() || isClickable || isLongClickable ||
            isEditable || isScrollable || isCheckable

    @Suppress("DEPRECATION")
    private fun recycle(n: AccessibilityNodeInfo?) {
        if (Build.VERSION.SDK_INT < 33) runCatching { n?.recycle() }
    }

    private fun walkAll(mapper: CoordMapper, limit: Int, accept: (AccessibilityNodeInfo) -> Boolean): Snapshot {
        val out = ArrayList<UiNodeData>()
        var truncated = false
        val screen = Rect(0, 0, mapper.screenW, mapper.screenH)
        val windows = try { service.windows.sortedByDescending { it.layer } } catch (_: Throwable) { emptyList() }
        val roots = ArrayList<AccessibilityNodeInfo>()
        for (w in windows) w.root?.let { roots += it }
        if (roots.isEmpty()) service.rootInActiveWindow?.let { roots += it }

        fun walk(node: AccessibilityNodeInfo, depth: Int, pkg: String) {
            if (truncated) return
            if (!node.isVisibleToUser) return
            var childDepth = depth
            val r = Rect()
            node.getBoundsInScreen(r)
            if (r.intersect(screen) && r.width() > 0 && r.height() > 0 && accept(node)) {
                if (out.size >= limit) { truncated = true; return }
                val flags = ArrayList<String>(4)
                if (node.isClickable) flags += "click"
                if (node.isLongClickable) flags += "long"
                if (node.isEditable) flags += "edit"
                if (node.isScrollable) flags += "scroll"
                if (node.isCheckable) flags += "check"
                if (node.isChecked) flags += "checked"
                if (node.isFocused) flags += "focus"
                if (node.isSelected) flags += "sel"
                if (!node.isEnabled) flags += "disabled"
                val secret = node.isPassword
                out += UiNodeData(
                    index = out.size,
                    depth = depth,
                    cls = node.className?.toString()?.substringAfterLast('.') ?: "View",
                    text = if (secret) "••••" else node.text?.toString().orEmpty(),
                    desc = node.contentDescription?.toString().orEmpty(),
                    id = node.viewIdResourceName?.let { if (it.contains(":id/")) it.substringAfter(":id/") else it }.orEmpty(),
                    l = mapper.toImageX(r.left.toFloat()), t = mapper.toImageY(r.top.toFloat()),
                    r = mapper.toImageX(r.right.toFloat()), b = mapper.toImageY(r.bottom.toFloat()),
                    flags = flags,
                    windowPkg = pkg,
                )
                childDepth = depth + 1
            }
            for (i in 0 until node.childCount) {
                val c = node.getChild(i) ?: continue
                walk(c, childDepth, pkg)
                recycle(c)
                if (truncated) return
            }
        }
        for (root in roots) {
            walk(root, 0, root.packageName?.toString() ?: "?")
            recycle(root)
            if (truncated) break
        }
        return Snapshot(out, truncated)
    }
}
