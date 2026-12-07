package app.hands.core.settings

import android.content.Context
import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.core.booleanPreferencesKey
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.intPreferencesKey
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import app.hands.core.util.Token
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.stateIn

data class SettingsState(
    val loaded: Boolean = false,
    val port: Int = 8765,
    val token: String = "",
    val touchIndicators: Boolean = true,
    val tunnelProvider: String = "auto",
    val screenshotMaxSide: Int = 1600,
    val language: String = "system",
    val keepRunning: Boolean = true,
    val remoteEnabled: Boolean = false,
    val onboardingDone: Boolean = false,
    val wasRunning: Boolean = false,
    val keepHandsKeyboard: Boolean = false,
    /** Batched steps start at least [PACE_MS] apart so the owner can watch. */
    val visiblePace: Boolean = true,
)

private val Context.store: DataStore<Preferences> by preferencesDataStore(name = "hands_settings")

/** DataStore-backed settings. The token lives here: it is app-private storage (SPEC §0). */
class Settings(private val context: Context, scope: CoroutineScope) {
    private object K {
        val port = intPreferencesKey("port")
        val token = stringPreferencesKey("token")
        val touch = booleanPreferencesKey("touch_indicators")
        val provider = stringPreferencesKey("tunnel_provider_v2") // v2: default changed to "auto"
        val maxSide = intPreferencesKey("screenshot_max_side")
        val language = stringPreferencesKey("language")
        val keep = booleanPreferencesKey("keep_running")
        val remote = booleanPreferencesKey("remote_enabled")
        val onboarding = booleanPreferencesKey("onboarding_done")
        val wasRunning = booleanPreferencesKey("was_running")
        val keepKbd = booleanPreferencesKey("keep_hands_keyboard")
        val pace = booleanPreferencesKey("visible_pace")
    }

    val state: StateFlow<SettingsState> = context.store.data.map { p ->
        SettingsState(
            loaded = true,
            port = p[K.port] ?: 8765,
            token = p[K.token].orEmpty(),
            touchIndicators = p[K.touch] ?: true,
            tunnelProvider = p[K.provider] ?: "auto",
            screenshotMaxSide = p[K.maxSide] ?: 1600,
            language = p[K.language] ?: "system",
            keepRunning = p[K.keep] ?: true,
            remoteEnabled = p[K.remote] ?: false,
            onboardingDone = p[K.onboarding] ?: false,
            wasRunning = p[K.wasRunning] ?: false,
            keepHandsKeyboard = p[K.keepKbd] ?: false,
            visiblePace = p[K.pace] ?: true,
        )
    }.stateIn(scope, SharingStarted.Eagerly, SettingsState())

    /** Suspends until loaded, creating a token on first run. */
    suspend fun ready(): SettingsState {
        val s = state.first { it.loaded }
        if (s.token.isBlank()) {
            // Atomic: concurrent callers must not overwrite each other's freshly minted token.
            context.store.edit { if (it[K.token].isNullOrBlank()) it[K.token] = Token.generate() }
            return state.first { it.loaded && it.token.isNotBlank() }
        }
        return s
    }

    suspend fun regenerateToken() { context.store.edit { it[K.token] = Token.generate() } }
    suspend fun setPort(v: Int) { context.store.edit { it[K.port] = v.coerceIn(1024, 65535) } }
    suspend fun setTouchIndicators(v: Boolean) { context.store.edit { it[K.touch] = v } }
    suspend fun setTunnelProvider(v: String) { context.store.edit { it[K.provider] = v } }
    suspend fun setScreenshotMaxSide(v: Int) { context.store.edit { it[K.maxSide] = v } }
    suspend fun setLanguage(v: String) { app.hands.ui.LocaleHelper.save(context, v); context.store.edit { it[K.language] = v } }
    suspend fun setKeepRunning(v: Boolean) { context.store.edit { it[K.keep] = v } }
    suspend fun setRemoteEnabled(v: Boolean) { context.store.edit { it[K.remote] = v } }
    suspend fun setOnboardingDone(v: Boolean) { context.store.edit { it[K.onboarding] = v } }
    suspend fun setKeepHandsKeyboard(v: Boolean) { context.store.edit { it[K.keepKbd] = v } }
    suspend fun setVisiblePace(v: Boolean) { context.store.edit { it[K.pace] = v } }
    suspend fun setWasRunning(v: Boolean) { context.store.edit { it[K.wasRunning] = v } }
}
