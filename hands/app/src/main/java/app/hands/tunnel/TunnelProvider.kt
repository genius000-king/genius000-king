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
    /** Default: try pinggy (SSH on 443, passes most firewalls/carriers) then localhost.run (SSH on 22). */
    const val AUTO = "auto"
    const val LOCALHOST_RUN = "localhost.run"
    const val PINGGY = "pinggy"

    private fun pinggy() = SshTunnelProvider(PINGGY, "pinggy", host = "free.pinggy.io", port = 443, user = "a", remotePort = 0)
    private fun localhostRun() = SshTunnelProvider(LOCALHOST_RUN, "localhost.run", host = "localhost.run", port = 22, user = "nokey", remotePort = 80)

    fun byId(id: String): TunnelProvider = when (id) {
        PINGGY -> pinggy()
        LOCALHOST_RUN -> localhostRun()
        else -> ChainTunnelProvider(AUTO, "Auto", listOf(pinggy(), localhostRun()))
    }

    val all = listOf(AUTO, PINGGY, LOCALHOST_RUN)
}
