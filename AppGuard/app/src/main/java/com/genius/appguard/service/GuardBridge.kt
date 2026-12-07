package com.genius.appguard.service

import android.content.ComponentName
import android.content.Context
import android.provider.Settings
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow

/**
 * In-process link between the UI and the accessibility service.
 * Both live in the same process, so plain StateFlows are enough — no binder, no broadcasts.
 */
object GuardBridge {

    data class PickRequest(val packageName: String, val appLabel: String)

    private val _serviceConnected = MutableStateFlow(false)
    val serviceConnected: StateFlow<Boolean> = _serviceConnected.asStateFlow()

    private val _pickRequest = MutableStateFlow<PickRequest?>(null)
    /** Set by the UI; the service shows its floating "select" capsule once this app is on screen. */
    val pickRequest: StateFlow<PickRequest?> = _pickRequest.asStateFlow()

    private val _lastCreatedRuleId = MutableStateFlow<String?>(null)
    /** The rule just created by the on-screen picker, so the dashboard can open it for fine tuning. */
    val lastCreatedRuleId: StateFlow<String?> = _lastCreatedRuleId.asStateFlow()

    internal fun onServiceConnected() { _serviceConnected.value = true }
    internal fun onServiceDisconnected() { _serviceConnected.value = false; _pickRequest.value = null }

    fun requestPick(packageName: String, appLabel: String) { _pickRequest.value = PickRequest(packageName, appLabel) }
    fun cancelPick() { _pickRequest.value = null }

    internal fun onRuleCreated(ruleId: String) {
        _pickRequest.value = null
        _lastCreatedRuleId.value = ruleId
    }

    fun consumeCreatedRule() { _lastCreatedRuleId.value = null }

    /** True when the user switched the service on in system settings (it may still be starting). */
    fun isEnabledInSettings(context: Context): Boolean {
        val expected = ComponentName(context, GuardAccessibilityService::class.java)
        val enabled = Settings.Secure.getString(context.contentResolver, Settings.Secure.ENABLED_ACCESSIBILITY_SERVICES)
            ?: return false
        return enabled.split(':').any { ComponentName.unflattenFromString(it) == expected }
    }
}

// Test hooks (same module only).
internal fun GuardBridge.onServiceConnectedForTest() = onServiceConnected()
internal fun GuardBridge.onServiceDisconnectedForTest() = onServiceDisconnected()
internal fun GuardBridge.onRuleCreatedForTest(id: String) = onRuleCreated(id)
