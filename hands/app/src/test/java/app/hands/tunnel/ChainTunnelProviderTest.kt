package app.hands.tunnel

import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.flow.toList
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class ChainTunnelProviderTest {
    private class Fake(override val id: String, val ok: Boolean) : TunnelProvider {
        override val displayName = id
        var calls = 0
        override fun connect(localPort: Int): Flow<TunnelState> = flow {
            calls++
            emit(TunnelState.Connecting())
            if (!ok) throw IllegalStateException("$id down")
            emit(TunnelState.Connected("https://$id.example"))
        }
    }

    @Test fun fallsBackToNextProvider() = runBlocking {
        val a = Fake("a", ok = false); val b = Fake("b", ok = true)
        val states = ChainTunnelProvider("auto", "Auto", listOf(a, b)).connect(1).toList()
        assertEquals(TunnelState.Connected("https://b.example"), states.last())
        assertEquals(1, a.calls); assertEquals(1, b.calls)
    }

    @Test fun firstSuccessSkipsTheRest() = runBlocking {
        val a = Fake("a", ok = true); val b = Fake("b", ok = true)
        ChainTunnelProvider("auto", "Auto", listOf(a, b)).connect(1).toList()
        assertEquals(0, b.calls)
    }

    @Test fun allFailingReportsEveryReason() = runBlocking {
        val err = runCatching { ChainTunnelProvider("auto", "Auto", listOf(Fake("a", false), Fake("b", false))).connect(1).toList() }.exceptionOrNull()
        assertTrue(err!!.message!!.contains("a: a down") && err.message!!.contains("b: b down"))
    }
}
