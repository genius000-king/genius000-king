package app.hands.ui

import app.hands.core.AppGraph
import app.hands.core.Connection
import app.hands.core.log.LogEvent
import app.hands.core.settings.SettingsState
import app.hands.device.ScreenRecorder
import app.hands.mcp.ServerState
import app.hands.tunnel.TunnelState
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.flow

object UiStateBuilder {
    fun flow(g: AppGraph, perms: StateFlow<Perms>, forceOnboarding: StateFlow<Boolean>, version: String): Flow<UiState> {
        val ticker = flow { while (true) { emit(g.eventLog.requestsInLast(60_000)); delay(2000) } }
        val flows: List<Flow<Any?>> = listOf(
            g.settings.state, g.server.state, g.connection, g.tunnel.state, g.eventLog.events, g.eventLog.actionCount,
            g.recorder.state, g.recorder.lastVideo, perms, forceOnboarding, ticker, g.server.paused,
        )
        return combine(flows) { a ->
            @Suppress("UNCHECKED_CAST")
            val s = a[0] as SettingsState
            val p = a[8] as Perms
            val c = a[2] as Connection
            UiState(
                perms = p,
                showOnboarding = (a[9] as Boolean) || !p.accessibility || !s.onboardingDone,
                server = a[1] as ServerState,
                ip = c.ip, localUrl = c.localUrl, remoteUrl = c.remoteUrl,
                tunnel = a[3] as TunnelState,
                settings = s,
                events = a[4] as List<LogEvent>,
                actionCount = a[5] as Int,
                clients = a[10] as Int,
                recording = a[6] as ScreenRecorder.State,
                hasLastVideo = a[7] != null,
                version = version,
                paused = a[11] as Boolean,
            )
        }
    }
}
