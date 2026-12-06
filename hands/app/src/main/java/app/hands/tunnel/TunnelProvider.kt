package app.hands.tunnel

import kotlinx.coroutines.flow.Flow

/** A way of exposing 127.0.0.1:[localPort] on a public HTTPS URL. */
interface TunnelProvider {
    val id: String
    val displayName: String

    /**
     * Cold flow: connecting starts on collection, cancelling the collector disconnects.
     * Emits [TunnelState.Connecting], then [TunnelState.Connected], and completes (or throws)
     * when the connection is lost.
     */
    fun connect(localPort: Int): Flow<TunnelState>
}

object TunnelProviders {
    const val LOCALHOST_RUN = "localhost.run"
    const val PINGGY = "pinggy"

    fun byId(id: String): TunnelProvider = when (id) {
        PINGGY -> SshTunnelProvider(PINGGY, "pinggy", host = "a.pinggy.io", port = 443, user = "a", remotePort = 0)
        else -> SshTunnelProvider(LOCALHOST_RUN, "localhost.run", host = "localhost.run", port = 22, user = "nokey", remotePort = 80)
    }

    val all = listOf(LOCALHOST_RUN, PINGGY)
}
