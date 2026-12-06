package app.hands.mcp

/** Tiny public status page at `GET /`. Contains no secrets. */
object StatusPage {
    fun html(version: String): String = """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Hands</title><style>
html,body{margin:0;height:100%;background:#0D0D0E;color:#F2F1EE;font:16px system-ui,sans-serif}
body{display:flex;align-items:center;justify-content:center;background:radial-gradient(circle at 50% 35%,#1C1C1E,#0D0D0E 70%)}
.card{background:rgba(22,22,23,.92);border:1px solid rgba(255,255,255,.08);border-radius:28px;padding:28px 32px;max-width:420px;text-align:center}
h1{margin:0 0 6px;font-size:26px}.dot{display:inline-block;width:8px;height:8px;border-radius:50%;background:#34D27B;margin-inline-end:8px;box-shadow:0 0 0 4px rgba(52,210,123,.18)}
p{color:#8E8E93;line-height:1.6;margin:8px 0}code{background:#1E1E20;border-radius:8px;padding:2px 8px;color:#F2F1EE}</style></head>
<body><div class="card"><h1>Hands · أيدي</h1><p><span class="dot"></span>Running · v$version</p>
<p>This phone exposes an MCP server. Add the private link from the app to your AI client.</p><p>Endpoint: <code>/mcp/&lt;token&gt;</code></p></div></body></html>"""
}
