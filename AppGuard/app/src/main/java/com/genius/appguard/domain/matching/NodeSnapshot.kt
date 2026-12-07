package com.genius.appguard.domain.matching

import com.genius.appguard.domain.geometry.IntRect

/**
 * Immutable copy of the bits of an AccessibilityNodeInfo we care about.
 * Taking a snapshot lets the matcher and the picker run as plain Kotlin (and be tested on the JVM).
 */
data class NodeSnapshot(
    val bounds: IntRect,
    val viewId: String?,
    val className: String?,
    val text: String?,
    val contentDescription: String?,
    val clickable: Boolean,
    val longClickable: Boolean = false,
    /** Child indexes from the window root down to this node. Empty when unknown. */
    val indexPath: List<Int> = emptyList(),
    val packageName: String? = null,
    /** Index of the window this node belongs to inside the scan. */
    val windowIndex: Int = 0,
) {
    val isInteractive: Boolean get() = clickable || longClickable

    /** Nodes worth offering in the picker: something the user can act on or recognise. */
    val isMeaningful: Boolean
        get() = isInteractive || !viewId.isNullOrBlank() || !text.isNullOrBlank() || !contentDescription.isNullOrBlank()

    val label: String?
        get() = contentDescription?.takeIf { it.isNotBlank() }
            ?: text?.takeIf { it.isNotBlank() }
            ?: viewId?.substringAfter(":id/")?.takeIf { it.isNotBlank() }
}
