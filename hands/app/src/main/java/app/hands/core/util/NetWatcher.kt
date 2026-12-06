package app.hands.core.util

import android.content.Context
import android.net.ConnectivityManager
import android.net.LinkProperties
import android.net.Network
import kotlinx.coroutines.channels.awaitClose
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.callbackFlow
import kotlinx.coroutines.flow.distinctUntilChanged

/** Emits the current LAN IPv4 (or null) and re-emits whenever connectivity changes. */
object NetWatcher {
    fun localIp(context: Context): Flow<String?> = callbackFlow {
        val cm = context.getSystemService(Context.CONNECTIVITY_SERVICE) as ConnectivityManager
        trySend(Net.localIpv4(context))
        val cb = object : ConnectivityManager.NetworkCallback() {
            override fun onAvailable(network: Network) { trySend(Net.localIpv4(context)) }
            override fun onLost(network: Network) { trySend(Net.localIpv4(context)) }
            override fun onLinkPropertiesChanged(network: Network, lp: LinkProperties) { trySend(Net.localIpv4(context)) }
        }
        try { cm.registerNetworkCallback(android.net.NetworkRequest.Builder().build(), cb) } catch (_: Throwable) {}
        awaitClose { runCatching { cm.unregisterNetworkCallback(cb) } }
    }.distinctUntilChanged()
}
