package app.hands.tunnel

import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.flow

/**
 * Tries each provider in order until one issues a URL. Once a provider has connected, its loss
 * ends the flow (the manager reconnects from the top). If all fail, the error names each reason.
 */
class ChainTunnelProvider(
    override val id: String,
    override val displayName: String,
    private val providers: List<TunnelProvider>,
) : TunnelProvider {
    override fun connect(localPort: Int): Flow<TunnelState> = flow {
        val errors = mutableListOf<String>()
        for (p in providers) {
            var connected = false
            try {
                p.connect(localPort).collect { st ->
                    if (st is TunnelState.Connected) connected = true
                    emit(st)
                }
                if (connected) return@flow
                errors += "${p.displayName}: closed"
            } catch (e: kotlinx.coroutines.CancellationException) {
                throw e
            } catch (t: Throwable) {
                if (connected) throw t
                errors += "${p.displayName}: ${t.message ?: t.javaClass.simpleName}"
            }
        }
        throw IllegalStateException(errors.joinToString(" · "))
    }
}
