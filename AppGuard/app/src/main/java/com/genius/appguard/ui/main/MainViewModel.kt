package com.genius.appguard.ui.main

import android.content.Context
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.genius.appguard.data.InstalledApp
import com.genius.appguard.di.AppContainer
import com.genius.appguard.domain.model.BlockRule
import com.genius.appguard.domain.model.GuardSettings
import com.genius.appguard.service.GuardBridge
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch

data class AppRules(val packageName: String, val appLabel: String, val rules: List<BlockRule>)

data class DashboardState(
    val settings: GuardSettings = GuardSettings(),
    val serviceConnected: Boolean = false,
    val serviceEnabledInSettings: Boolean = false,
    val groups: List<AppRules> = emptyList(),
    val pickRequest: GuardBridge.PickRequest? = null,
) {
    val allRules: List<BlockRule> get() = groups.flatMap { it.rules }
    val activeRules: Int get() = allRules.count { it.enabled }
    val protectedApps: Int get() = groups.count { g -> g.rules.any { it.enabled } }
    val blockedAttempts: Long get() = allRules.sumOf { it.blockedCount }
    val isGuarding: Boolean get() = serviceConnected && settings.protectionEnabled && activeRules > 0
}

class MainViewModel(private val container: AppContainer) : ViewModel() {

    private val repo = container.rules
    private val enabledInSettings = MutableStateFlow(false)

    val state: StateFlow<DashboardState> = combine(
        repo.rules, repo.settings, GuardBridge.serviceConnected, enabledInSettings, GuardBridge.pickRequest,
    ) { rules, settings, connected, enabled, pick ->
        DashboardState(
            settings = settings,
            serviceConnected = connected,
            serviceEnabledInSettings = enabled,
            groups = rules.groupBy { it.packageName }
                .map { (pkg, list) -> AppRules(pkg, list.first().appLabel, list.sortedBy { it.createdAt }) }
                .sortedBy { it.appLabel.lowercase() },
            pickRequest = pick,
        )
    }.stateIn(viewModelScope, SharingStarted.Eagerly, DashboardState())

    private val _apps = MutableStateFlow<List<InstalledApp>?>(null)
    val apps: StateFlow<List<InstalledApp>?> = _apps.asStateFlow()

    val createdRuleId: StateFlow<String?> = GuardBridge.lastCreatedRuleId

    fun refresh(context: Context) {
        enabledInSettings.value = GuardBridge.isEnabledInSettings(context)
        viewModelScope.launch { _apps.value = container.apps.launchableApps() }
    }

    fun setProtection(enabled: Boolean) = viewModelScope.launch {
        repo.updateSettings { it.copy(protectionEnabled = enabled) }
    }

    fun setRuleEnabled(id: String, enabled: Boolean) = viewModelScope.launch { repo.setEnabled(id, enabled) }

    fun saveRule(rule: BlockRule) = viewModelScope.launch { repo.upsert(rule) }

    private var pendingSave: kotlinx.coroutines.Job? = null

    /** Editor changes arrive on every slider frame; write once things settle. */
    fun saveRuleSoon(rule: BlockRule) {
        pendingSave?.cancel()
        pendingSave = viewModelScope.launch {
            kotlinx.coroutines.delay(250)
            repo.upsert(rule)
        }
    }

    fun deleteRule(id: String) = viewModelScope.launch {
        pendingSave?.cancel() // a late autosave must not resurrect the rule
        repo.delete(id)
    }

    fun rule(id: String): BlockRule? = repo.rules.value.firstOrNull { it.id == id }

    /** Arms the on-screen picker and opens the target app. Returns false if the app cannot be launched. */
    fun startPicking(context: Context, packageName: String, label: String): Boolean {
        val intent = container.apps.launchIntent(packageName) ?: return false
        GuardBridge.requestPick(packageName, label)
        intent.addFlags(android.content.Intent.FLAG_ACTIVITY_NEW_TASK)
        context.startActivity(intent)
        return true
    }

    fun cancelPicking() = GuardBridge.cancelPick()
    fun consumeCreatedRule() = GuardBridge.consumeCreatedRule()
}
