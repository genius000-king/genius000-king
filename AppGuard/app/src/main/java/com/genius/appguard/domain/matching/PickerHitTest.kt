package com.genius.appguard.domain.matching

/**
 * Decides which element the user means when they tap a point in the picker.
 *
 * The tap usually lands on an icon or a label that sits *inside* the real button, so we
 * collect every meaningful node under the finger and order them from the smallest to the
 * largest. The default choice is the smallest *interactive* one (the actual button);
 * the picker lets the user walk up/down this chain with "أكبر / أصغر".
 */
object PickerHitTest {

    data class Result(val chain: List<NodeSnapshot>, val selectedIndex: Int) {
        val selected: NodeSnapshot get() = chain[selectedIndex]
        fun canGrow() = selectedIndex < chain.lastIndex
        fun canShrink() = selectedIndex > 0
        fun grow() = if (canGrow()) copy(selectedIndex = selectedIndex + 1) else this
        fun shrink() = if (canShrink()) copy(selectedIndex = selectedIndex - 1) else this
    }

    fun hit(nodes: List<NodeSnapshot>, x: Int, y: Int, screenArea: Long): Result? {
        val under = nodes
            .filter { it.bounds.contains(x, y) && !it.bounds.isEmpty }
            // A node covering (almost) the whole screen is a root/container, not something to block.
            .filter { screenArea <= 0 || it.bounds.area < screenArea * 0.92 }
            .distinctBy { Triple(it.bounds, it.viewId, it.indexPath) }
        if (under.isEmpty()) return null
        val chain = under.filter { it.isMeaningful }.ifEmpty { under }.sortedBy { it.bounds.area }
        val firstInteractive = chain.indexOfFirst { it.isInteractive }
        return Result(chain, if (firstInteractive >= 0) firstInteractive else 0)
    }
}
