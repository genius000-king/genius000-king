package com.genius.appguard.data

import android.util.AtomicFile
import android.util.Log
import com.genius.appguard.domain.model.BlockRule
import com.genius.appguard.domain.model.GuardSettings
import com.genius.appguard.domain.repository.RuleRepository
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json
import java.io.File

/**
 * Rules live in one small JSON document written atomically (write-to-temp then rename),
 * so a crash or power loss mid-write never leaves a corrupt file.
 *
 * A handful of rules does not justify a database; the [RuleRepository] interface keeps
 * the door open to swap in Room later without touching the UI or the service.
 */
class JsonRuleRepository(file: File) : RuleRepository {

    @Serializable
    private data class Document(
        val version: Int = 1,
        val settings: GuardSettings = GuardSettings(),
        val rules: List<BlockRule> = emptyList(),
    )

    private val atomicFile = AtomicFile(file)
    private val mutex = Mutex()
    private val initial: Document = read()

    private val _rules = MutableStateFlow(initial.rules)
    private val _settings = MutableStateFlow(initial.settings)
    override val rules: StateFlow<List<BlockRule>> = _rules.asStateFlow()
    override val settings: StateFlow<GuardSettings> = _settings.asStateFlow()

    override suspend fun upsert(rule: BlockRule) = mutate { rules ->
        val index = rules.indexOfFirst { it.id == rule.id }
        if (index >= 0) rules.toMutableList().also { it[index] = rule } else rules + rule
    }

    override suspend fun delete(ruleId: String) = mutate { rules -> rules.filterNot { it.id == ruleId } }

    override suspend fun setEnabled(ruleId: String, enabled: Boolean) = mutate { rules ->
        rules.map { if (it.id == ruleId) it.copy(enabled = enabled) else it }
    }

    override suspend fun recordBlockedAttempt(ruleId: String) = mutate { rules ->
        val now = System.currentTimeMillis()
        rules.map { if (it.id == ruleId) it.copy(blockedCount = it.blockedCount + 1, lastBlockedAt = now) else it }
    }

    override suspend fun updateSettings(transform: (GuardSettings) -> GuardSettings) {
        mutex.withLock {
            _settings.value = transform(_settings.value)
            persist()
        }
    }

    private suspend fun mutate(transform: (List<BlockRule>) -> List<BlockRule>) {
        mutex.withLock {
            _rules.value = transform(_rules.value)
            persist()
        }
    }

    private suspend fun persist() = withContext(Dispatchers.IO) {
        val payload = json.encodeToString(Document.serializer(), Document(settings = _settings.value, rules = _rules.value))
        val stream = atomicFile.startWrite()
        try {
            stream.write(payload.toByteArray(Charsets.UTF_8))
            atomicFile.finishWrite(stream)
        } catch (t: Throwable) {
            atomicFile.failWrite(stream)
            Log.e(TAG, "Could not save rules", t)
        }
    }

    private fun read(): Document = try {
        if (!atomicFile.baseFile.exists()) Document()
        else json.decodeFromString(Document.serializer(), atomicFile.readFully().toString(Charsets.UTF_8))
    } catch (t: Throwable) {
        Log.e(TAG, "Rules file unreadable, starting empty", t)
        Document()
    }

    companion object {
        private const val TAG = "AppGuard/Rules"
        val json = Json { ignoreUnknownKeys = true; encodeDefaults = true }
    }
}
