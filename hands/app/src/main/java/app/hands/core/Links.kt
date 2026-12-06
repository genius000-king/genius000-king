package app.hands.core

/** Builds the connection URLs shown in the UI, notification and Connect sheet. */
object Links {
    fun local(ip: String?, port: Int, token: String): String? = ip?.let { "http://$it:$port/mcp/$token" }

    fun remote(publicBase: String?, token: String): String? =
        publicBase?.trimEnd('/')?.let { "$it/mcp/$token" }

    fun live(base: String, token: String) = "${base.trimEnd('/')}/live/$token"

    fun claudeCode(url: String) = "claude mcp add --transport http hands $url"

    fun json(url: String) = "{\"mcpServers\":{\"hands\":{\"type\":\"http\",\"url\":\"$url\"}}}"

    /** http://host:8765/mcp/k3J9…6MoE : keeps 4 chars of each end of the token so the link stays recognisable. */
    fun maskMiddle(url: String): String = Regex("(/mcp/)([^/?#]+)").replace(url) { m ->
        val t = m.groupValues[2]
        if (t.length <= 10) m.value else m.groupValues[1] + t.take(4) + "…" + t.takeLast(4)
    }

    /** Two tidy lines for display: host, then the masked path. */
    fun display(url: String): String = maskMiddle(url).replace("/mcp/", "\n/mcp/")

    /** Same URL with the secret hidden, for logs and screenshots. */
    fun mask(url: String): String = url.replace(Regex("/mcp/[^/?#]+"), "/mcp/••••••")
}
