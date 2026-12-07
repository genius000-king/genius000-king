package app.hands.tunnel

import com.jcraft.jsch.Channel
import com.jcraft.jsch.JSch
import com.jcraft.jsch.Session
import com.jcraft.jsch.UserInfo
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.channels.awaitClose
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.callbackFlow
import kotlinx.coroutines.flow.flowOn
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import java.util.Properties

/**
 * SSH reverse tunnel in pure Kotlin/JSch (SPEC §4): `ssh -R remotePort:127.0.0.1:localPort user@host`,
 * reading the public URL from the session's stdout. Host keys are accepted on first use.
 */
class SshTunnelProvider(
    override val id: String,
    override val displayName: String,
    private val host: String,
    private val port: Int,
    private val user: String,
    private val remotePort: Int,
    private val connectTimeoutMs: Int = 15_000,
    private val urlTimeoutMs: Long = 30_000,
    private val keepAliveMs: Int = 15_000,
) : TunnelProvider {

    override fun connect(localPort: Int): Flow<TunnelState> = callbackFlow {
        trySend(TunnelState.Connecting())
        var session: Session? = null
        var channel: Channel? = null
        val worker = launch(Dispatchers.IO) {
            try {
                val jsch = JSch()
                val s = jsch.getSession(user, host, port)
                session = s
                s.setPassword(ByteArray(0))
                s.setUserInfo(AcceptAll)
                s.setConfig(Properties().apply {
                    put("StrictHostKeyChecking", "no") // accept-new: documented in docs/DECISIONS.md
                    put("PreferredAuthentications", "none,password,keyboard-interactive,publickey")
                    // Android's JCE lacks X25519/Ed25519 before API 33: use JSch's Bouncy Castle implementations.
                    put("xdh", "com.jcraft.jsch.bc.XDH")
                    put("keypairgen.eddsa", "com.jcraft.jsch.bc.KeyPairGenEdDSA")
                    put("ssh-ed25519", "com.jcraft.jsch.bc.SignatureEd25519")
                    put("kex", "curve25519-sha256,curve25519-sha256@libssh.org,ecdh-sha2-nistp256,ecdh-sha2-nistp384,diffie-hellman-group14-sha256,diffie-hellman-group16-sha512,diffie-hellman-group-exchange-sha256")
                })
                s.setServerAliveInterval(keepAliveMs)
                s.setServerAliveCountMax(3)
                try { s.connect(connectTimeoutMs) } catch (e: com.jcraft.jsch.JSchException) {
                    throw IllegalStateException(friendly(e), e)
                }

                s.setPortForwardingR(null, remotePort, "127.0.0.1", localPort)

                val ch = s.openChannel("shell")
                channel = ch
                val input = ch.inputStream
                ch.connect(connectTimeoutMs)

                val seen = StringBuilder()
                val buf = ByteArray(2048)
                val deadline = System.currentTimeMillis() + urlTimeoutMs
                var announced = false
                while (isActive && s.isConnected) {
                    if (input.available() > 0) {
                        val n = input.read(buf)
                        if (n < 0) break
                        seen.append(String(buf, 0, n, Charsets.UTF_8))
                        if (seen.length > 64_000) seen.delete(0, seen.length - 32_000)
                        if (!announced) {
                            TunnelUrlParser.parse(seen.toString())?.let { announced = true; trySend(TunnelState.Connected(it)) }
                        }
                    } else {
                        if (!announced && System.currentTimeMillis() > deadline) throw IllegalStateException("The tunnel host did not return a public URL")
                        if (ch.isClosed) break
                        Thread.sleep(150)
                    }
                }
                if (announced) close(IllegalStateException("Tunnel connection lost"))
                else close(IllegalStateException("Tunnel closed before a URL was issued"))
            } catch (t: Throwable) {
                if (isActive) close(t)
            }
        }
        awaitClose {
            worker.cancel()
            runCatching { channel?.disconnect() }
            runCatching { session?.disconnect() }
        }
    }.flowOn(Dispatchers.IO)

    private fun friendly(e: Throwable): String {
        val m = (e.cause?.message ?: e.message ?: e.javaClass.simpleName)
        return when {
            m.contains("timeout", true) || m.contains("timed out", true) -> "$host:$port timed out (network may block it)"
            m.contains("refused", true) -> "$host:$port refused"
            m.contains("UnknownHost", true) || e.cause is java.net.UnknownHostException -> "cannot resolve $host"
            else -> m
        }
    }

    private object AcceptAll : UserInfo {
        override fun getPassphrase(): String? = null
        override fun getPassword(): String = ""
        override fun promptPassword(message: String?) = true
        override fun promptPassphrase(message: String?) = false
        override fun promptYesNo(message: String?) = true
        override fun showMessage(message: String?) {}
    }
}
