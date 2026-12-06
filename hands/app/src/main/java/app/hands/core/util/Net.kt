package app.hands.core.util

import android.content.Context
import android.net.ConnectivityManager
import android.net.NetworkCapabilities
import java.net.Inet4Address
import java.net.NetworkInterface

object Net {
    private val LAN_NAME = Regex("^(wlan|ap|swlan|eth|rndis|softap)\\d*$")

    /** (interface name, IPv4 literal) pairs -> best LAN address, preferring wlan over hotspot/ethernet. */
    fun pickLanIp(candidates: List<Pair<String, String>>): String? {
        val ok = candidates.filter { (name, ip) -> LAN_NAME.matches(name) && isPrivate(ip) }
        return (ok.firstOrNull { it.first.startsWith("wlan") } ?: ok.firstOrNull())?.second
    }

    fun isPrivate(ip: String): Boolean {
        val p = ip.split('.').mapNotNull { it.toIntOrNull() }
        if (p.size != 4) return false
        return p[0] == 10 || (p[0] == 172 && p[1] in 16..31) || (p[0] == 192 && p[1] == 168)
    }

    /** Local IPv4 of the active Wi-Fi/Ethernet network, or a hotspot interface; null when not on a LAN. */
    fun localIpv4(context: Context): String? {
        val cm = context.getSystemService(Context.CONNECTIVITY_SERVICE) as? ConnectivityManager
        try {
            val net = cm?.activeNetwork
            val caps = net?.let { cm.getNetworkCapabilities(it) }
            if (caps != null && (caps.hasTransport(NetworkCapabilities.TRANSPORT_WIFI) || caps.hasTransport(NetworkCapabilities.TRANSPORT_ETHERNET))) {
                cm.getLinkProperties(net)?.linkAddresses?.map { it.address }?.filterIsInstance<Inet4Address>()
                    ?.firstOrNull { !it.isLoopbackAddress }?.hostAddress?.let { return it }
            }
        } catch (_: Throwable) {}
        return try {
            val list = ArrayList<Pair<String, String>>()
            NetworkInterface.getNetworkInterfaces()?.toList()?.filter { it.isUp && !it.isLoopback }?.forEach { ni ->
                ni.inetAddresses.toList().filterIsInstance<Inet4Address>().forEach { a -> a.hostAddress?.let { list += ni.name to it } }
            }
            pickLanIp(list)
        } catch (_: Throwable) { null }
    }
}
