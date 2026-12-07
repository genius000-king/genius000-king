package com.genius.appguard.service.picker

import com.genius.appguard.domain.matching.NodeSnapshot

/**
 * A frozen copy of the target app's screen taken the moment the user pressed "تحديد".
 * [nodes] carry their *visible* bounds (already clipped by the window and anything above it).
 */
data class PickerSession(
    val packageName: String,
    val appLabel: String,
    val nodes: List<NodeSnapshot>,
    val screenWidth: Int,
    val screenHeight: Int,
)
