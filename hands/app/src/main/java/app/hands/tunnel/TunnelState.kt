package app.hands.tunnel

sealed interface TunnelState {
    data object Idle : TunnelState
    data class Connecting(val attempt: Int = 1) : TunnelState
    data class Connected(val publicUrl: String) : TunnelState
    /** Lost or failed; a retry is scheduled in [retryInMs]. */
    data class Failed(val message: String, val retryInMs: Long) : TunnelState
}
