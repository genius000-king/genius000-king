package com.genius.appguard.domain.matching

import com.genius.appguard.domain.geometry.IntRect
import com.genius.appguard.domain.model.NodeSignature
import com.genius.appguard.domain.model.RelativeRect
import kotlin.math.hypot

/**
 * Finds the element(s) a rule points at inside a fresh snapshot of the screen.
 *
 * The strongest identity wins:
 *  1. resource id (stable across languages, screen sizes and app updates in most apps);
 *  2. visible text / content description (exact match);
 *  3. the structural path inside the window plus the class name.
 *
 * When several nodes qualify (list rows sharing one id) we either return all of them
 * ([matchAll]) or the single best one: same label, same path, then nearest to where
 * the element was when it was picked.
 */
object NodeMatcher {

    fun match(
        signature: NodeSignature,
        nodes: List<NodeSnapshot>,
        screenWidth: Int,
        screenHeight: Int,
        matchAll: Boolean,
    ): List<NodeSnapshot> {
        val visible = nodes.filterNot { it.bounds.isEmpty }
        val candidates = candidatesFor(signature, visible)
        if (candidates.isEmpty()) return emptyList()
        if (matchAll || candidates.size == 1) return candidates
        return listOf(candidates.maxBy { score(signature, it, screenWidth, screenHeight) })
    }

    private fun candidatesFor(sig: NodeSignature, nodes: List<NodeSnapshot>): List<NodeSnapshot> {
        val id = sig.viewId?.takeIf { it.isNotBlank() }
        if (id != null) return nodes.filter { it.viewId == id }

        val text = sig.text?.takeIf { it.isNotBlank() }
        val desc = sig.contentDescription?.takeIf { it.isNotBlank() }
        if (text != null || desc != null) {
            val byLabel = nodes.filter {
                (text != null && it.text == text) || (desc != null && it.contentDescription == desc)
            }
            // Prefer the same widget type when the label is reused (a title and a button both saying "Call").
            val sameClass = byLabel.filter { sig.className == null || it.className == sig.className }
            return sameClass.ifEmpty { byLabel }
        }

        if (sig.indexPath.isNotEmpty()) {
            return nodes.filter { it.indexPath == sig.indexPath && (sig.className == null || it.className == sig.className) }
        }
        return emptyList()
    }

    private fun score(sig: NodeSignature, node: NodeSnapshot, screenWidth: Int, screenHeight: Int): Double {
        var s = 0.0
        if (!sig.text.isNullOrBlank() && node.text == sig.text) s += 4.0
        if (!sig.contentDescription.isNullOrBlank() && node.contentDescription == sig.contentDescription) s += 4.0
        if (sig.indexPath.isNotEmpty() && node.indexPath == sig.indexPath) s += 3.0
        if (sig.className != null && node.className == sig.className) s += 1.0
        val rel = sig.relativeBounds
        if (rel != null && screenWidth > 0 && screenHeight > 0) {
            val dx = node.bounds.centerX / screenWidth - rel.centerX
            val dy = node.bounds.centerY / screenHeight - rel.centerY
            s -= hypot(dx.toDouble(), dy.toDouble()) * 2.0 // at most ~2.8 for opposite corners
        }
        return s
    }

    /**
     * Is [node] (e.g. the source of a click event) the element this rule protects?
     * Used to catch a tap that slipped through. Structure-only rules cannot be checked
     * from a single node, so they never match here (no false "Back" presses).
     */
    fun isProtectedElement(signature: NodeSignature, node: NodeSnapshot, matchAll: Boolean): Boolean {
        val id = signature.viewId?.takeIf { it.isNotBlank() }
        val text = signature.text?.takeIf { it.isNotBlank() }
        val desc = signature.contentDescription?.takeIf { it.isNotBlank() }
        return when {
            id != null -> {
                if (node.viewId != id) return false
                // Single-row rules on shared ids: the label must agree when both sides have one.
                matchAll ||
                    (text == null || node.text.isNullOrBlank() || node.text == text) &&
                    (desc == null || node.contentDescription.isNullOrBlank() || node.contentDescription == desc)
            }
            text != null || desc != null ->
                (text != null && node.text == text) || (desc != null && node.contentDescription == desc)
            else -> false
        }
    }

    fun relative(bounds: IntRect, screenWidth: Int, screenHeight: Int): RelativeRect? {
        if (screenWidth <= 0 || screenHeight <= 0) return null
        return RelativeRect(
            bounds.left.toFloat() / screenWidth,
            bounds.top.toFloat() / screenHeight,
            bounds.right.toFloat() / screenWidth,
            bounds.bottom.toFloat() / screenHeight,
        )
    }

    fun signatureOf(node: NodeSnapshot, screenWidth: Int, screenHeight: Int) = NodeSignature(
        viewId = node.viewId?.takeIf { it.isNotBlank() },
        className = node.className,
        text = node.text?.takeIf { it.isNotBlank() }?.take(MAX_LABEL),
        contentDescription = node.contentDescription?.takeIf { it.isNotBlank() }?.take(MAX_LABEL),
        indexPath = node.indexPath,
        relativeBounds = relative(node.bounds, screenWidth, screenHeight),
    )

    private const val MAX_LABEL = 200
}
