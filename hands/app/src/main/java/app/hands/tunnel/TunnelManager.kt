package app.hands.tunnel

import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharedFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asSharedFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.catch
import kotlinx.coroutines.flow.collect
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch

/** Keeps a [TunnelProvider] connected: reconnects with 2,4,8…60 s backoff and reports URL changes. */
class TunnelManager(private val scope: CoroutineScope) {
    private val _state = MutableStateFlow<TunnelState>(TunnelState.Idle)
    val state: StateFlow<TunnelState> = _state.asStateFlow()

    private val _linkChanged = MutableSharedFlow<String>(extraBufferCapacity = 4)
    /** Emits the new public URL when it differs from the previous one ("Link changed — re-share it"). */
    val linkChanged: SharedFlow<String> = _linkChanged.asSharedFlow()

    private var job: Job? = null
    private var lastUrl: String? = null

    @Synchronized
    fun start(provider: TunnelProvider, localPort: Int) {
        stop()
        lastUrl = null
        job = scope.launch {
            var attempt = 0
            while (isActive) {
                _state.value = TunnelState.Connecting(attempt + 1)
                var error: String? = null
                var wasConnected = false
                provider.connect(localPort)
                    .catch { error = it.message ?: it.javaClass.simpleName }
                    .collect { st ->
                        when (st) {
                            is TunnelState.Connected -> {
                                wasConnected = true
                                attempt = 0
                                val prev = lastUrl
                                lastUrl = st.publicUrl
                                if (prev != null && prev != st.publicUrl) _linkChanged.tryEmit(st.publicUrl)
                                _state.value = st
                            }
                            is TunnelState.Connecting -> if (!wasConnected) _state.value = st
                            else -> Unit
                        }
                    }
                if (!isActive) break
                attempt++
                val wait = Backoff.delayMs(attempt)
                _state.value = TunnelState.Failed(error ?: "Connection lost", wait)
                delay(wait)
            }
        }
    }

    @Synchronized
    fun stop() {
        job?.cancel()
        job = null
        _state.value = TunnelState.Idle
    }

    /** Skip the backoff wait and try now (UI "Retry" button). */
    fun retryNow(provider: TunnelProvider, localPort: Int) = start(provider, localPort)
}
