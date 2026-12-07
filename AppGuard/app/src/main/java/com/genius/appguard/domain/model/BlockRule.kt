package com.genius.appguard.domain.model

import kotlinx.serialization.Serializable

/**
 * A single "do not touch this" rule: which app, which element, and how the shield looks.
 */
@Serializable
data class BlockRule(
    val id: String,
    val packageName: String,
    val appLabel: String,
    val name: String,
    val signature: NodeSignature,
    val style: OverlayStyle = OverlayStyle(),
    val enabled: Boolean = true,
    /** When true every element that matches the signature is shielded (e.g. all list rows with that id). */
    val matchAll: Boolean = false,
    /** Safety net: if a tap still reaches the element (reported as a click), press Back at once. */
    val undoLeaks: Boolean = true,
    val createdAt: Long = System.currentTimeMillis(),
    val blockedCount: Long = 0,
    val lastBlockedAt: Long = 0,
)

/**
 * What we remember about an element so we can find it again after rotation, scrolling,
 * a different screen size or the next launch of the app.
 *
 * Priority when searching: [viewId] -> [text]/[contentDescription] -> [indexPath].
 * [relativeBounds] is only used to break ties between several equal candidates.
 */
@Serializable
data class NodeSignature(
    val viewId: String? = null,
    val className: String? = null,
    val text: String? = null,
    val contentDescription: String? = null,
    val indexPath: List<Int> = emptyList(),
    val relativeBounds: RelativeRect? = null,
) {
    val isUsable: Boolean
        get() = !viewId.isNullOrBlank() || !text.isNullOrBlank() ||
            !contentDescription.isNullOrBlank() || indexPath.isNotEmpty()

    /** Human readable description of what we lock on to. */
    val strategy: MatchStrategy
        get() = when {
            !viewId.isNullOrBlank() -> MatchStrategy.VIEW_ID
            !text.isNullOrBlank() || !contentDescription.isNullOrBlank() -> MatchStrategy.LABEL
            else -> MatchStrategy.STRUCTURE
        }
}

enum class MatchStrategy { VIEW_ID, LABEL, STRUCTURE }

/** A rectangle expressed as fractions (0..1) of the screen it was captured on. */
@Serializable
data class RelativeRect(val left: Float, val top: Float, val right: Float, val bottom: Float) {
    val centerX: Float get() = (left + right) / 2f
    val centerY: Float get() = (top + bottom) / 2f
}

@Serializable
enum class OverlayShape { CIRCLE, ROUNDED, CROSS }

@Serializable
enum class ShieldColor(val argb: Long) {
    IVORY(0xFFF1EFE9),
    RED(0xFFFF5A5F),
    AMBER(0xFFFFB547),
    GREEN(0xFF3DDC84),
    BLUE(0xFF6AA8FF),
}

@Serializable
data class OverlayStyle(
    val shape: OverlayShape = OverlayShape.ROUNDED,
    val color: ShieldColor = ShieldColor.RED,
    /** 0.15 .. 1.0 — how opaque the shield is. */
    val opacity: Float = 0.85f,
    /** Extra margin around the element, in dp. 0 = exactly the element. */
    val paddingDp: Int = 4,
    val message: String = DEFAULT_MESSAGE,
    val showMessage: Boolean = true,
    val vibrate: Boolean = true,
) {
    companion object {
        const val DEFAULT_MESSAGE = "هذا الإجراء غير مصرح به"
    }
}

@Serializable
data class GuardSettings(
    val protectionEnabled: Boolean = true,
)
