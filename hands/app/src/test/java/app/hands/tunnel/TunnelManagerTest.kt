package app.hands.tunnel

import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.test.StandardTestDispatcher
import kotlinx.coroutines.test.TestScope
import kotlinx.coroutines.test.advanceTimeBy
import kotlinx.coroutines.test.runCurrent
import kotlinx.coroutines.test.runTest
import kotlinx.coroutines.awaitCancellation
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import kotlinx.coroutines.launch

@OptIn(ExperimentalCoroutinesApi::class)
class TunnelManagerTest {
    private class Scripted(val script: List<suspend kotlinx.coroutines.flow.FlowCollector<TunnelState>.() -> Unit>) : TunnelProvider {
        override val id = "t"; override val displayName = "t"
        var calls = 0
        override fun connect(localPort: Int): Flow<TunnelState> { val s = script[minOf(calls++, script.lastIndex)]; return flow { s() } }
    }

    @Test fun reconnectsWithBackoffAndReportsLinkChange() = runTest {
        val p = Scripted(listOf(
            { emit(TunnelState.Connected("https://a.lhr.life")); throw IllegalStateException("lost") },
            { emit(TunnelState.Connected("https://b.lhr.life")); awaitCancellation() },
        ))
        val scope = TestScope(StandardTestDispatcher(testScheduler))
        val m = TunnelManager(scope.backgroundScope)
        val changes = mutableListOf<String>()
        scope.backgroundScope.launchCollect(m.linkChanged) { changes += it }
        m.start(p, 8765)
        scope.runCurrent()
        assertTrue(m.state.value is TunnelState.Failed)
        assertEquals(2000L, (m.state.value as TunnelState.Failed).retryInMs)
        scope.advanceTimeBy(2100)
        assertEquals(TunnelState.Connected("https://b.lhr.life"), m.state.value)
        assertEquals(listOf("https://b.lhr.life"), changes)
        m.stop()
        assertEquals(TunnelState.Idle, m.state.value)
    }

    @Test fun failuresGrowBackoff() = runTest {
        val p = Scripted(listOf({ throw java.io.IOException("unreachable") }))
        val scope = TestScope(StandardTestDispatcher(testScheduler))
        val m = TunnelManager(scope.backgroundScope)
        m.start(p, 1)
        scope.runCurrent()
        assertEquals(2000L, (m.state.value as TunnelState.Failed).retryInMs)
        assertEquals("unreachable", (m.state.value as TunnelState.Failed).message)
        scope.advanceTimeBy(2001); scope.runCurrent()
        assertEquals(4000L, (m.state.value as TunnelState.Failed).retryInMs)
        scope.advanceTimeBy(4001); scope.runCurrent()
        assertEquals(8000L, (m.state.value as TunnelState.Failed).retryInMs)
        m.stop()
    }

    private fun <T> kotlinx.coroutines.CoroutineScope.launchCollect(f: Flow<T>, block: (T) -> Unit) {
        this.launch { f.collect { block(it) } }
    }
}
