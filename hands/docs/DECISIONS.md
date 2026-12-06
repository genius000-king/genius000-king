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

## M7/M8 addenda

- **Screenshots are opt-in (`-Pscreenshots`).** Roborazzi NATIVE graphics needs `nativeruntime-dist-compat`, which Maven Central refused with HTTP 429 (Retry-After ~11 h) in the build environment. The default build therefore uses Robolectric LEGACY smoke tests (layout, semantics, clicks, en + ar). `docs/screens/*.png` were NOT produced and no visual review was done. To produce them where Central works: `./gradlew testDebugUnitTest -Pscreenshots -Proborazzi.test.record=true --tests 'app.hands.ui.Screens*Test'`. A mirror was deliberately not used.
- **R8 enabled for release** (minify + resource shrinking). Keep rules: all of JSch (it loads algorithms by class name), all of Ktor, kotlinx.serialization.json, service/accessibility entry points. The build, lint, and unit tests pass and the APK is signed with the release key, but the minified APK has never been run on a device. If a release-only crash appears, set `isMinifyEnabled = false` in app/build.gradle.kts first.
- `docs/icon-512.png` is a Pillow approximation of the vector launcher icon, not a render of it.
- Lint: `UnusedContentLambdaTargetStateParameter` suppressed on RecordCard (content derives from `rec` by design).
