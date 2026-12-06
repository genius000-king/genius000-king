package app.hands.tunnel

import app.hands.core.log.EventLog
import app.hands.mcp.FakeDevice
import app.hands.mcp.McpDispatcher
import app.hands.mcp.McpServer
import app.hands.mcp.ToolRegistry
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.withTimeout
import org.apache.sshd.server.Environment
import org.apache.sshd.server.ExitCallback
import org.apache.sshd.server.SshServer
import org.apache.sshd.server.auth.UserAuthNoneFactory
import org.apache.sshd.server.channel.ChannelSession
import org.apache.sshd.server.command.Command
import org.apache.sshd.server.forward.AcceptAllForwardingFilter
import org.apache.sshd.server.keyprovider.SimpleGeneratorHostKeyProvider
import org.apache.sshd.server.shell.ShellFactory
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Rule
import org.junit.Test
import org.junit.rules.TemporaryFolder
import java.io.InputStream
import java.io.OutputStream
import java.net.HttpURLConnection
import java.net.ServerSocket
import java.net.URL

/**
 * End-to-end check of SshTunnelProvider against an in-process SSH server that behaves like
 * localhost.run: no-auth login, prints the public URL banner on the shell, accepts remote forwards.
 */
class SshTunnelIntegrationTest {
    @get:Rule val tmp = TemporaryFolder()
    private lateinit var sshd: SshServer
    private lateinit var mcp: McpServer
    private val token = "secret-token-12345"

    private class Banner : Command {
        private var out: OutputStream? = null
        override fun setInputStream(`in`: InputStream?) {}
        override fun setOutputStream(out: OutputStream?) { this.out = out }
        override fun setErrorStream(err: OutputStream?) {}
        override fun setExitCallback(callback: ExitCallback?) {}
        override fun start(channel: ChannelSession, env: Environment) {
            out!!.write("Welcome to localhost.run!\r\nabc123def.lhr.life tunneled with tls termination, https://abc123def.lhr.life\r\n".toByteArray())
            out!!.flush()
        }
        override fun destroy(channel: ChannelSession) {}
    }

    @Before fun up() {
        sshd = SshServer.setUpDefaultServer()
        sshd.port = 0
        sshd.keyPairProvider = SimpleGeneratorHostKeyProvider(tmp.newFile("hostkey.ser").toPath())
        sshd.userAuthFactories = listOf(UserAuthNoneFactory.INSTANCE)
        sshd.forwardingFilter = AcceptAllForwardingFilter.INSTANCE
        sshd.shellFactory = ShellFactory { Banner() }
        sshd.start()
    }

    @After fun down() { runCatching { mcp.stop() }; sshd.stop(true) }

    @Test fun forwardsTrafficAndParsesUrl() = runBlocking {
        val localPort = ServerSocket(0).use { it.localPort }
        val remotePort = ServerSocket(0).use { it.localPort }
        val log = EventLog()
        mcp = McpServer(localPort, { token }, McpDispatcher(ToolRegistry(FakeDevice()), log, "1.0"), log, "1.0")
        mcp.start()

        val provider = SshTunnelProvider("test", "test", "127.0.0.1", sshd.port, "nokey", remotePort, urlTimeoutMs = 10_000)
        val up = kotlinx.coroutines.CompletableDeferred<TunnelState.Connected>()
        val job = kotlinx.coroutines.GlobalScope.launch {
            provider.connect(localPort).collect { if (it is TunnelState.Connected) up.complete(it) }
        }
        try {
        val connected = withTimeout(30_000) { up.await() }
        assertEquals("https://abc123def.lhr.life", connected.publicUrl)

        // traffic entering the "public" side of the tunnel reaches the local MCP server
        val c = URL("http://127.0.0.1:$remotePort/mcp/$token").openConnection() as HttpURLConnection
        c.requestMethod = "POST"; c.doOutput = true
        c.outputStream.use { it.write("""{"jsonrpc":"2.0","id":1,"method":"ping"}""".toByteArray()) }
        assertEquals(200, c.responseCode)
        assertTrue(c.inputStream.readBytes().decodeToString().contains("\"result\""))
        } finally { job.cancel() }
    }

    @Test fun unreachableHostFails() = runBlocking {
        val closed = ServerSocket(0).use { it.localPort }
        val provider = SshTunnelProvider("t", "t", "127.0.0.1", closed, "nokey", 80, connectTimeoutMs = 2000)
        val r = runCatching { withTimeout(15_000) { provider.connect(1).first { it is TunnelState.Connected } } }
        assertTrue(r.isFailure)
    }
}
