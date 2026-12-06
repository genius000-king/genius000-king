package app.hands.core

import android.content.Context
import app.hands.BuildConfig
import app.hands.core.log.EventLog
import app.hands.core.settings.Settings
import app.hands.core.util.NetWatcher
import app.hands.device.HandsAccessibilityService
import app.hands.device.ScreenRecorder
import app.hands.mcp.ServerState
import app.hands.mcp.ServerController
import app.hands.tunnel.TunnelManager
import app.hands.tunnel.TunnelState
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch

/** What the UI / notification show as the connection URLs. */
data class Connection(val ip: String?, val localUrl: String?, val remoteUrl: String?)

/** Manual DI singleton (SPEC §1). */
class AppGraph(val app: Context) {
    val scope = CoroutineScope(SupervisorJob() + Dispatchers.Default)
    val settings = Settings(app, scope)
    val eventLog = EventLog()
    val recorder = ScreenRecorder(app, scope)
    val server = ServerController(app, settings, eventLog, recorder, BuildConfig.VERSION_NAME)
    val tunnel = TunnelManager(scope)

    private val ip: StateFlow<String?> = NetWatcher.localIp(app).stateIn(scope, SharingStarted.Eagerly, null)
    val localIp: StateFlow<String?> get() = ip

    val connection: StateFlow<Connection> = combine(settings.state, ip, tunnel.state, server.state) { s, ip, t, srv ->
        // Use the port the server actually bound to: changing the port while running must not change the link.
        val port = (srv as? ServerState.Running)?.port ?: s.port
        Connection(
            ip,
            if (s.token.isBlank()) null else Links.local(ip, port, s.token),
            if (s.token.isBlank()) null else Links.remote((t as? TunnelState.Connected)?.publicUrl, s.token),
        )
    }.stateIn(scope, SharingStarted.Eagerly, Connection(null, null, null))

    init {
        scope.launch { settings.ready() }
        scope.launch {
            settings.state.collect {
                HandsAccessibilityService.indicatorsWanted = it.touchIndicators
                HandsAccessibilityService.instance.value?.applyIndicatorSetting()
            }
        }
    }
}
