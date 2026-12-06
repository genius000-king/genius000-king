package app.hands.core

/** Builds the connection URLs shown in the UI, notification and Connect sheet. */
object Links {
    fun local(ip: String?, port: Int, token: String): String? = ip?.let { "http://$it:$port/mcp/$token" }

    fun remote(publicBase: String?, token: String): String? =
        publicBase?.trimEnd('/')?.let { "$it/mcp/$token" }

    fun live(base: String, token: String) = "${base.trimEnd('/')}/live/$token"

    fun claudeCode(url: String) = "claude mcp add --transport http hands $url"

    fun json(url: String) = "{\"mcpServers\":{\"hands\":{\"type\":\"http\",\"url\":\"$url\"}}}"

    /** Same URL with the secret hidden, for logs and screenshots. */
    fun mask(url: String): String = url.replace(Regex("/mcp/[^/?#]+"), "/mcp/••••••")
}
