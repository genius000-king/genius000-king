package com.genius.appguard.domain.repository

import com.genius.appguard.domain.model.BlockRule
import com.genius.appguard.domain.model.GuardSettings
import kotlinx.coroutines.flow.StateFlow

interface RuleRepository {
    val rules: StateFlow<List<BlockRule>>
    val settings: StateFlow<GuardSettings>

    suspend fun upsert(rule: BlockRule)
    suspend fun delete(ruleId: String)
    suspend fun setEnabled(ruleId: String, enabled: Boolean)
    suspend fun recordBlockedAttempt(ruleId: String)
    suspend fun updateSettings(transform: (GuardSettings) -> GuardSettings)
}
