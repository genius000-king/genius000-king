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

- **Screenshots are opt-in (`-Pscreenshots`)**: `./gradlew testDebugUnitTest -Pscreenshots -Proborazzi.test.record=true --tests 'app.hands.ui.Screens*Test'` writes `docs/screens/{ar,en}/*.png`. Roborazzi needs `nativeruntime-dist-compat`, resolved through an exclusive Google-hosted Maven Central mirror repo declared in `settings.gradle.kts` for that one artifact. Robolectric renders the sheet blur as a blob and freezes infinite animations at one frame; that is expected.
- **R8 disabled for v1.0 (`isMinifyEnabled = false`, `isShrinkResources = false`).** A minified build cannot be verified on a device here, and a release-only reflection crash (JSch loads algorithms by class name; Ktor and serialization use reflection) would waste the first test. The keep rules in `proguard-rules.pro` remain for when minification is re-enabled and tested on hardware.
- `docs/icon-512.png` is rendered from the real adaptive-icon vector drawables by `IconExportTest` (screenshot source set), not approximated.
- Lint: `UnusedContentLambdaTargetStateParameter` suppressed on RecordCard (content derives from `rec` by design).

## Final pass (review + redesign)

- **UI simplified, overrides SPEC §7 "Screens"** (tokens, background, glass, motion rules unchanged): one main screen, no tabs. Header (icon + name, settings circle), 150dp PowerOrb with one status line, a Link card (masked URL with eye toggle, full-width Copy pill that morphs to "Copied", "Access from anywhere" toggle = remote tunnel, "How do I connect?"), and a Live section with the last 3 actions plus "All", which opens the full log (with the record control) as a bottom sheet. Stats grid removed. Connect sheet = QR + link + one collapsible Claude Code command + MCP note (+ a small "Watch live" link). Settings sheet = touch indicators, language, "New link", and a collapsible Advanced (port, keep running, tunnel provider, screenshot size, permissions setup). Onboarding = one permission per step with progress dots, auto-advance on grant, "Skip" on optional steps, ending on an animated check.
- **Latin digits everywhere** (reference style): all formatted numbers go through `Formatters`/`%s`; durations are `0.6 s`; relative times are "now / 5 s ago / 1 min ago".
- **URL display**: token masked as `k3J9…6MoE` (`Links.maskMiddle`), eye toggle reveals it, Copy always copies the full URL.
- **Segmented control rewritten**: one measured Row, indicator drawn behind it from the same width with the origin mirrored in RTL. The old version mis-sized the indicator on tab 2 in RTL. A pixel test checks both labels and indicator position in en and ar (screenshot source set).
- **Launcher icon redesigned**: single solid dot, two hairline ripples that fade around the circle (sweep gradient), cool glow, monochrome variant.
- **Review findings rejected/deferred**: SSH host key pinning (documented decision; accept-new is not persisted, so first-use pinning is not implemented, risk accepted for v1.0).
- **Rate limiter key** now uses the LAST `X-Forwarded-For` entry (the one the tunnel appended); the client-supplied first entry is ignored. Supersedes the earlier "first entry" decision.

## Second redesign: one job, one primary thing per state

The user found the previous main screen cluttered. The app has one job (hand the AI a link), so each state now shows one primary element and at most three tappable things.

- Main OFF: only a settings circle button, the touch-mark (icon dot plus two breathing hairline ripples), the name, one tagline, and a pinned "تشغيل" pill. PowerOrb is removed.
- Main ON: the pill morphs into the link ticket (one glass card that is the whole copy button). The touch-mark rises and shrinks. A 2-option segmented control picks local or remote (selecting remote starts the tunnel). A one-line activity ticker opens the log sheet. A pinned outlined "إيقاف" pill stops the server. The eye toggle and "كيف أربطه؟" are removed from main.
- Settings is a full screen with a slide transition, replacing the sheet. It has grouped cards (link, behavior, recording, permissions, collapsed advanced) and a footer with the version.
- Connect and Log stay as bottom sheets, reached from Settings and from the ticker.
- Replaced and deleted: PowerOrb, tabs, stat tiles, the earlier single-screen layout. Onboarding and all visual tokens and motion rules are unchanged.
- Limits: screenshots are Robolectric renders (blur and animation timing are approximate). No device run was done.

## v1.2 — tunnel fixes
- **Pinggy host is `free.pinggy.io:443`** (current official free endpoint; `a.pinggy.io` was outdated).
- **Default provider is "auto"**: pinggy first (SSH over 443 passes most carrier/Wi-Fi firewalls), then localhost.run (SSH on 22, often blocked on mobile networks). Settings key bumped to `tunnel_provider_v2` so old installs pick up the new default.
- **Bouncy Castle added** so JSch can do curve25519 key exchange and Ed25519 host keys on Android < 13, whose JCE lacks X25519/Ed25519 (a likely cause of handshake failure on device).
- **The failure reason is shown** on the link card (e.g. "pinggy: … timed out · localhost.run: … refused") instead of a generic failure.
- Not verifiable from the build container: its network blocks raw SSH, so neither provider could be reached from here.

## v1.4: speed and optimization

Measured on a real phone over the tunnel: about 1.3 s per tool call (network plus a 350 ms settle). 104 `swipe` calls took 2m18s.

- **Fewer round trips.** New `draw` (many polylines in one call, caps 200 strokes / 2000 points), `path` (one stroke), and `batch` (up to 50 action steps, one result line per step, `stop_on_error` default true, one optional screenshot at the end). `DrawPlanner` is pure: it validates, splits strokes longer than the system's maximum gesture duration (chunks share endpoints) and packs consecutive strokes into as few `dispatchGesture` calls as the system allows (max strokes and duration per gesture, 12 ms lift gap). Each stroke is one Path through all points. Comet trails are drawn for at most 60 strokes per call.
- **Faster settle.** Quiet window 200 ms (was 350), max 1500 ms (was 2500). Every action tool takes `settle: auto|none`; inside `batch` the default is auto with a 150 ms quiet window. The policy travels in the coroutine context (`SettleContext`), so the DeviceApi signatures did not change.
- **type_text verification.** `TextEntry` sets text, re-reads the field, and if it is not what was meant (Samsung Notes kept only "Hello, th") restores the previous content and pastes via the clipboard in 500-char chunks, then verifies again. The result states the method and whether it was verified. Password fields are verified by length only.
- **WebView text.** The tree walker calls `refresh()` on WebView nodes, does not prune web descendants by `isVisibleToUser`, and also reads hintText / stateDescription. `get_ui_tree` gains `max_nodes` (default 400, max 1500) and `format=text_only` (visible texts with centers). The service already had `flagIncludeNotImportantViews`.
- **Screenshots.** `quality` (1-100, default 80). Scaling draws into one reusable bitmap and encoding reuses one output stream. Scale and encode times are logged under the tag HandsShot.
- **Server.** Nothing in the server forces `Connection: close` (covered by a test). Responses containing an image are written straight to the socket, Base64 in 48 KB slices, with no giant intermediate String.
- **Unverified.** No device run for this version. Behaviour that depends on Android (multi-stroke gestures with a gap, paste into rich editors, WebView subtree population, real latency gains) is untested on hardware; only the pure logic and the MCP layer are covered by JVM tests.

## v1.6: move like a human, type instantly

- **Event-driven chaining.** `wait_for` (text / id / desc / package, `gone`, default timeout 3 s) polls every 40 ms and on every accessibility event. `tap_element` and the new `type_into` wait for their target themselves and act the instant it exists. `open_app` returns as soon as the target owns the foreground window and accepts `then` steps. In `batch`, a step followed by an element-targeted step does not settle; before coordinate-only steps (and at the end) it settles briefly (quiet 80 ms, max 800 ms). The same defaults apply to single actions. Waiting goes through `DeviceApi.nowMs/awaitUiEvent`, so JVM tests run on virtual time and assert that a calculator batch performs no sleeps at all.
- **Hands keyboard.** An `InputMethodService` with one slim bar. The accessibility service reaches it in-process. `type_text` order: Hands keyboard `commitText` (chunks of 4000) with read-back where the editor allows it; switch to it via `SoftKeyboardController` on API 33+ and back afterwards (setting "stay on the Hands keyboard" keeps it); `ACTION_SET_TEXT` with verification; clipboard paste as the last resort, reported as such. A commit that cannot be read back is reported as unverified and never re-typed, to avoid duplicates. With the keyboard active, `press_key` also supports tab, delete, arrows, escape and select_all. Onboarding has an optional step and Settings a status row.
- **Foreground package.** Taken from the focused (else active, else top-most) application window, skipping system UI and the Samsung edge panel; the last window-state event is the fallback (`ForegroundResolver`).
- **Unverified on a device:** the < 1.5 s calculator timing, IME switching on One UI, `commitText` in Samsung Notes/Docs, and the foreground fix on the real window list.

## v1.7: visible pace, live status pill, fast list_files

- **Visible pace.** `batch` and `open_app.then` start consecutive steps at least 250 ms apart (`PaceGate`, injectable clock; a step that already took longer adds no delay) so the owner can watch. Setting `visiblePace` (default on, Settings > Behavior); off = gap 0, the previous fastest behaviour.
- **Status pill.** `TouchOverlay.status(text)` draws a dark pill at the top-center (fade 150 ms), hidden in screenshots with the rest of the overlay and only present when touch indicators are on. `ToolRegistry.call` reports every call and every batch step through `ActivityReporter` (labels from the pure `ActivityLabel`, Arabic or English per app language); after the outermost call it shows "Thinking…". Hidden after 20 s without calls, and at once on server stop or pause.
- **list_files is fast.** Image size + EXIF are read only with `details=true` (6000 files took about 2 minutes before); `file_info` still reads them. Max `limit` raised from 2000 to 10000.
- Unverified on a device: pill placement on cutout/RTL screens and the look of the pace.
