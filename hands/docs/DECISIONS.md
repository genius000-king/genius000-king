# Decisions & deviations

Format: decision — why.

- **AGP 8.13.2 / Kotlin 2.2.21 / Compose BOM 2025.09.00 / Ktor 3.2.3** — newest AGP 9 needs Gradle 9; spec fixes Gradle 8.14.3 and compileSdk 35, so we pin the newest toolchain combination that supports both. Newer Compose BOMs require compileSdk 36.
- **Icons are in-code vector paths (`HandsIcons`)** — avoids `material-icons-extended` (large) and keeps the app lean.
- **Fonts**: IBM Plex Sans Arabic 400/500/600/700 bundled in `res/font` (OFL license copy in `docs/FONT-OFL.txt`).
- **Tunnel host keys**: `StrictHostKeyChecking=no` (accept-new). The tunnel hosts are anonymous public services and the user's secret token, not the SSH identity, protects access; pinning keys would break on provider key rotation.
- **JSch kex list is pinned** to ECDH-nistp256/384 and DH-group14/16/exchange first, curve25519 last, because Android 11 JCE providers may lack X25519 and JSch would otherwise fail negotiation on some devices.
- **Pinggy** uses user `a`, remote port 0 (server-assigned). JSch's handling of an assigned remote port on pinggy could not be verified without network access to the provider; localhost.run (remote port 80) is the default. The SSH path is verified end to end against an in-process Apache MINA SSH server in `SshTunnelIntegrationTest`.
- **`screenshot.max_side` is sticky**: the model's last `max_side` stays in effect for later calls so the coordinate space never silently changes between a screenshot and the taps that follow.
- **`scroll` semantics**: `direction=down` reveals content further down (the finger moves up). Documented in the tool description.
- **Tool calls are serialized** with a mutex: one phone, one set of fingers.
- **Bad arguments** to a known tool return an `isError` tool result (so the model can self-correct); only unknown tool names are JSON-RPC `-32602`.
- **Rate limit key** is the client IP; for requests arriving via the local tunnel (127.0.0.1) the first `X-Forwarded-For` entry is used so one bad remote client cannot lock out every other client.
- **Live view** (`/live/{token}`) authenticates via the token in the path only (browsers cannot send Authorization headers on `<img>`), served by the same Ktor server; events are image-space touches shown by a small canvas overlay.
- **Recording** starts the system consent activity from the accessibility service context (exempt from background-start limits) and also posts a high-priority full-screen notification as a fallback.
