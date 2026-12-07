package app.hands.core

import android.content.Context
import androidx.test.core.app.ApplicationProvider
import app.hands.core.log.EventLog
import app.hands.core.settings.Settings
import app.hands.device.RecorderApi
import app.hands.mcp.ServerController
import app.hands.mcp.ServerState
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.withTimeout
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import java.net.ServerSocket

/** The LOCAL link (token + port) must survive stop/start and app restarts; only "new link" may change it. */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [34])
class StableLinkTest {
    private val ctx: Context = ApplicationProvider.getApplicationContext()
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Default)
    private val noRecorder = object : RecorderApi {
        override suspend fun start() = ""
        override suspend fun stop() = ""
    }

    private fun controller(s: Settings) = ServerController(ctx, s, EventLog(), noRecorder, "t")

    @Test fun tokenAndPortSurviveStopStartAndRestart() = runBlocking {
        withTimeout(30_000) {
            val free = ServerSocket(0).use { it.localPort }
            val s1 = Settings(ctx, scope)
            val token = s1.ready().token
            s1.setPort(free)
            assertTrue(token.length >= 16)

            val c = controller(s1)
            c.start()
            assertEquals(ServerState.Running::class, c.state.value::class)
            c.stop()
            c.start()
            c.stop()
            assertEquals(token, s1.ready().token)

            // "app restart": a new Settings instance over the same storage, ready() called again by the service
            val s2 = Settings(ctx, scope)
            val again = s2.ready()
            assertEquals(token, again.token)
            assertEquals(free, again.port)
            controller(s2).apply { start(); stop() }
            assertEquals(token, s2.ready().token)

            // only the explicit action rotates it
            s2.regenerateToken()
            assertFalse(token == s2.ready().token)
        }
    }

    @Test fun busyPortIsAnErrorNotASilentPortChange() = runBlocking {
        withTimeout(30_000) {
            val s = Settings(ctx, scope)
            s.ready()
            val blocker = ServerSocket(0)
            try {
                val busy = blocker.localPort
                s.setPort(busy)
                val c = controller(s)
                c.start()
                assertTrue("expected Error, got ${c.state.value}", c.state.value is ServerState.Error)
                assertEquals(busy, s.ready().port) // setting untouched: the link did not change
            } finally { blocker.close() }
        }
    }

    @Test fun pauseKeepsServerRunningAndResetsOnRestart() = runBlocking {
        withTimeout(30_000) {
            val free = ServerSocket(0).use { it.localPort }
            val s = Settings(ctx, scope); s.ready(); s.setPort(free)
            val c = controller(s)
            c.start()
            c.setPaused(true)
            assertTrue(c.paused.value)
            assertTrue(c.state.value is ServerState.Running)
            c.stop(); c.start()
            assertFalse(c.paused.value)
            c.stop()
        }
    }
}
