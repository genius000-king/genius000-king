# Hands / أيدي — Product & Engineering Spec

> Give any AI model a link. It gets hands on your Android phone: it sees the screen, taps,
> swipes, types, opens apps and manages files the way a person does, by touch. No root.

This document is the single source of truth. Implementers follow it exactly; when something is
ambiguous, pick the option that is most robust on a real device and note it in `docs/DECISIONS.md`.

---

## 0. Hard constraints

| Item | Value |
|---|---|
| Language / UI | Kotlin 2.x, Jetpack Compose (Material3 only as a base; the look is custom) |
| minSdk / target / compile | 30 / 35 / 35 |
| Root / Shizuku | **Not required.** Everything works on a stock phone. |
| Package | `app.hands` |
| App name | `Hands` (en) / `أيدي` (ar). Follows the system locale. Full RTL. |
| Build | `./gradlew assembleRelease` must produce an installable signed APK in this container. SDK at `/opt/android-sdk` (`local.properties: sdk.dir=/opt/android-sdk`). Gradle 8.14.3 is at `/opt/gradle/bin/gradle` (use it to generate the wrapper). JDK 21. |
| Signing | Release signed by a keystore at `hands/keystore/hands-release.jks` (generated with keytool, **gitignored**, passwords in gitignored `keystore.properties`). If missing, fall back to the debug key so the build never fails. |
| Dependencies | Keep lean: Compose BOM, Ktor server (CIO) + content negotiation not needed (use kotlinx.serialization JSON directly), kotlinx-serialization-json, kotlinx-coroutines, `com.github.mwiede:jsch` (SSH tunnel), `com.google.zxing:core` (QR), androidx.datastore-preferences, androidx.security-crypto is NOT needed (store token in DataStore; it's app-private). No Firebase, no analytics, no network calls other than the tunnel. |

---

## 1. Architecture

```
app.hands
├── HandsApp.kt                    Application: creates AppGraph (manual DI singleton)
├── core/
│   ├── AppGraph.kt                holds Settings, ServerController, EventLog, TunnelManager
│   ├── settings/Settings.kt       DataStore: port(8765), token, touchIndicators(true),
│   │                              tunnelProvider, screenshotMaxSide(1600), language
│   ├── log/EventLog.kt            in-memory ring buffer (500) + StateFlow<List<LogEvent>>
│   └── util/                      Net.kt (local IPv4 of wlan), Token.kt (32B SecureRandom base64url)
├── device/
│   ├── HandsAccessibilityService.kt   THE engine. Static `instance` StateFlow for others.
│   ├── Gestures.kt                tap, doubleTap, longPress, swipe, drag, pinch, path
│   ├── ScreenCapture.kt           takeScreenshot (API30) → Bitmap → scaled JPEG/PNG bytes
│   ├── UiTree.kt                  AccessibilityNodeInfo → compact JSON / text outline
│   ├── TextInput.kt               ACTION_SET_TEXT on focused/target node, clipboard-paste fallback
│   ├── Apps.kt                    list launchable apps, launch by package or fuzzy label
│   ├── Files.kt                   list/stat/move/copy/mkdir/delete/search under /storage/emulated/0
│   ├── TouchOverlay.kt            TYPE_ACCESSIBILITY_OVERLAY view drawing touch indicators
│   └── Recorder.kt                MediaProjection + MediaRecorder → Movies/Hands/*.mp4
├── mcp/
│   ├── McpServer.kt               Ktor CIO; routes; auth; JSON-RPC dispatch
│   ├── JsonRpc.kt                 request/response/error models
│   ├── Tools.kt                   tool registry: name, description, inputSchema, handler
│   └── LiveStream.kt              MJPEG endpoint for a human to watch (optional, see §6)
├── tunnel/
│   └── TunnelManager.kt           JSch remote forward → public HTTPS URL; auto-reconnect
├── service/
│   └── HandsService.kt            Foreground service owning server + tunnel + wakelock;
│                                  notification with "Stop" action (kill switch)
└── ui/
    ├── MainActivity.kt
    ├── theme/                     colors, type (bundled IBM Plex Sans Arabic), shapes, motion
    ├── components/                GlassCard, PillSegmented, CircleIconButton, PrimaryPill,
    │                              StatusDot, AnimatedBackground (grain + drifting glows),
    │                              BottomSheet (blurred scrim), CopyButton, QrCode, PowerOrb
    └── screens/                   Onboarding, Home, Activity, Connect (sheet), Settings (sheet)
```

The accessibility service is the only component that touches the screen. The MCP server calls it
through suspend functions; if the service is not running every device tool returns a clear MCP
tool error: `"Accessibility service is off. Ask the user to enable Hands in Settings → Accessibility."`

---

## 2. Device engine (accessibility service)

`res/xml/accessibility_config.xml`:
`canPerformGestures=true`, `canRetrieveWindowContent=true`, `canTakeScreenshot=true`,
`accessibilityFlags = flagDefault|flagRetrieveInteractiveWindows|flagReportViewIds|flagIncludeNotImportantViews`,
`accessibilityEventTypes = typeAllMask`, `notificationTimeout=50`, plus a user-facing description
string (en/ar) that honestly says what the app does.

### 2.1 Coordinate system (critical — get this right)
* There is ONE coordinate space exposed to the model: **the screenshot image space**.
* Real screen = `W×H` px (`WindowManager.currentWindowMetrics.bounds`, includes system bars).
* `scale = min(1, maxSide / max(W, H))`, default `maxSide = 1600`. Image = `round(W*scale) × round(H*scale)`.
* Every tool input coordinate is in image space → device px = `coord / scale`, clamped to screen.
* Every UI-tree bound reported is converted to image space.
* `device_info` and every screenshot result state: `"Coordinate space: {w}x{h} (matches screenshot). Origin top-left."`
* Rotation: recompute on every call.

### 2.2 Gestures (`dispatchGesture` + `GestureDescription`, awaited via callback → suspend)
| Op | Implementation |
|---|---|
| tap | single stroke, 1px path, 60 ms |
| double_tap | two taps 90 ms apart |
| long_press | stroke duration `duration_ms` (default 700) |
| swipe | line stroke, `duration_ms` default 300 |
| drag | `willContinue` stroke: hold 400 ms at start, then move over duration (for drag & drop, reordering icons) |
| pinch | two simultaneous strokes toward/away from center |
| path | polyline through ≤ 20 points |
Gesture cancelled → tool error "gesture was cancelled by the system".
After every action, **wait for UI to settle**: suspend until no `TYPE_WINDOW_CONTENT_CHANGED`/`TYPE_WINDOW_STATE_CHANGED`
for 350 ms, max 2500 ms. Return `{settled, foregroundPackage}` text.

### 2.3 Global actions
`home, back, recents, notifications, quick_settings, power_dialog, lock_screen, take_system_screenshot,
split_screen` via `performGlobalAction`. Keyboard `enter`/`search`: `ACTION_IME_ENTER` (API30) on focused input.

### 2.4 Screenshot
`takeScreenshot(Display.DEFAULT_DISPLAY, executor, callback)` → `HardwareBuffer` → `Bitmap.wrapHardwareBuffer` →
copy to ARGB_8888 → scale → JPEG q=85 (default) or PNG (`format:"png"`).
* Rate limit: Android allows ~1 call per second (`ERROR_TAKE_SCREENSHOT_INTERVAL_TIME_SHORT`). Enforce a
  minimum 1050 ms spacing internally (wait, don't fail).
* **Hide the touch overlay** during capture (set INVISIBLE, wait 2 frames ~34 ms, capture, restore).
* Option `grid: true` draws a labeled coordinate grid (every 100 image-px, thin 1px lines at 35% alpha,
  labels in small boxes on edges) to help the model aim.
* Secure windows (FLAG_SECURE, e.g. banking) come back black — say so in the result text if the image
  is ~uniformly black.

### 2.5 UI tree
Walk all `windows` (interactive windows incl. system UI, IME) — not just `rootInActiveWindow`.
For each node emit only if it is visible-to-user AND (has text OR contentDescription OR is clickable/
long-clickable/editable/scrollable/checkable). Fields: `i` (stable index for this snapshot),
`cls` (short class name), `text`, `desc`, `id` (resource id without package), `b` [l,t,r,b] in image space,
`c` center [x,y], flags string from `click,long,edit,scroll,check,checked,focus,sel,disabled`.
Output modes: `format:"outline"` (default, compact indented text, one line per node — cheapest in tokens)
and `format:"json"`. Cap 400 nodes; say if truncated. Recycle nodes (API < 33 safe practice).

### 2.6 Text input
`type_text(text, x?, y?, clear?, submit?)`: if x,y given tap there first and settle. Find focused
editable node (`findFocus(FOCUS_INPUT)` across windows). `clear` → set text to "" first. Set via
`ACTION_SET_TEXT` (append to existing unless clear). If no editable focused node → fallback: put text on
clipboard and `ACTION_PASTE` on focused node; if still none → error "No text field is focused; tap one first".
`submit` → `ACTION_IME_ENTER`.

### 2.7 Touch indicators (the visible "I tapped here")
`TouchOverlay` is a full-screen `View` added with `WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY`,
flags `NOT_FOCUSABLE | NOT_TOUCHABLE | LAYOUT_IN_SCREEN | LAYOUT_NO_LIMITS`, translucent. No
SYSTEM_ALERT_WINDOW permission needed. Draws (Canvas, hardware-accelerated, `ValueAnimator`s):
* **Tap**: off-white `#EFEDE7` filled dot 18dp that pops in (scale 0.4→1, overshoot) + ring expanding
  18→64dp while fading 0.9→0, 550 ms; soft outer glow. Double-tap = two staggered rings.
* **Long press**: ring that fills clockwise as a progress arc over the press duration, then ripple.
* **Swipe/drag/path**: comet trail — stroke following the finger position in real time (sync to gesture
  duration), width 10dp tapering, gradient alpha tail, fades out 400 ms after end; dot at head.
* **Pinch**: two dots with trails.
* Small label chip near the point for 900 ms: `tap`, `long press`, `swipe`, `type` (localized).
Toggle in settings (default ON). Indicators also appear in screen recordings (they're real pixels).

### 2.8 Apps
`list_apps(query?)` → launchable apps (`queryIntentActivities(MAIN/LAUNCHER)`, needs `<queries>` with
launcher intent in manifest) as `label — package`. `open_app(name_or_package)` → exact package, else
case-insensitive/diacritic-insensitive label match, else best fuzzy (contains / Levenshtein ≤ 2). Launch with
`FLAG_ACTIVITY_NEW_TASK` from the service context, then settle. Return what was launched.

### 2.9 Files (for "organize my photos")
Requires `MANAGE_EXTERNAL_STORAGE` (user grants once in onboarding; optional — file tools return a clear error
if not granted). Root = `/storage/emulated/0`; reject paths escaping it (canonicalize).
Tools: `list_files(path, recursive?, pattern?, limit=300)` → name, size, mtime, type (+ image WxH via
`BitmapFactory` bounds-only for images, and EXIF date if cheap), `move_files(items:[{from,to}])`,
`copy_files`, `make_dir`, `delete_files(paths)` (move to `/storage/emulated/0/.hands-trash/<timestamp>/`
instead of hard delete — reversible; say so), `file_info`. After writes, call `MediaScannerConnection.scanFile`
so the gallery updates.

### 2.10 Recording
`start_recording` / `stop_recording` tools and an in-app button. Uses MediaProjection: the consent dialog
must be accepted by the user **once per recording session** (Android policy). Flow: tool call → service
posts a high-priority notification + launches transparent `ProjectionPermissionActivity` → on grant,
`HandsService` switches foreground type to include `mediaProjection` and starts `MediaRecorder`
(H.264, screen-size capped to 1080p long side, 30 fps, 6 Mbps) → output `Movies/Hands/hands-<date>.mp4`
via MediaStore. If the user denies, the tool returns that. The tool can tell the model to tap "Start now" itself
(it can — it's on screen); document that in the tool description.

---

## 3. MCP server

Ktor CIO, bind `0.0.0.0:{port}` (default 8765). Implements **MCP Streamable HTTP** (JSON responses, no SSE
needed): spec versions accepted `2025-11-25`, `2025-06-18`, `2025-03-26` (echo the client's if in list, else
`2025-06-18`).

### Routes
* `POST /mcp/{token}` and `POST /mcp` with `Authorization: Bearer {token}` → JSON-RPC. Body may be a single
  request or a batch array. Notifications (no `id`) → HTTP 202 empty.
* `GET /mcp/...` → 405 (no server-initiated stream). `DELETE` → 200.
* `GET /` → tiny HTML status page (styled like the app, no secrets).
* `GET /live/{token}` → MJPEG viewer (see §6).
* Wrong/missing token → 401 JSON-RPC error, constant-time compare, and after 10 failures from an IP in 60 s
  → 429 for 5 min.
* Issue `Mcp-Session-Id` on initialize (UUID); accept requests without it too (lenient).
* CORS: allow `*` origins for `/mcp` with `Authorization, Content-Type, Mcp-Session-Id, Mcp-Protocol-Version`.

### Methods
`initialize` (serverInfo `{name:"hands", version}`, capabilities `{tools:{listChanged:false}}`, `instructions` —
a concise operating manual for the model, see below), `notifications/initialized`, `ping`, `tools/list`,
`tools/call`. Unknown → -32601.

Tool results: `content: [ {type:"text",text}, {type:"image",data:base64,mimeType} ]`, `isError` on failure.
Every call → EventLog entry (tool, args summary — never log full typed text over 40 chars, duration, ok/err)
and the UI animates it in.

### Server `instructions` (sent to the model)
```
You control a real Android phone through touch. Workflow: call `screenshot` (and `get_ui_tree` when you need
exact targets) → act with tap/swipe/type_text/press_key → verify with another screenshot. All coordinates are
in screenshot image space. Prefer element centers from get_ui_tree (`c`) over guessing from pixels.
The screen may change between calls; re-observe before critical taps. Destructive file deletes go to a trash
folder. The user sees a marker for every touch you make.
```

### Tool list (names, required args in bold)
`device_info`, `screenshot(grid?, format?, max_side?)`, `get_ui_tree(format?, include_all?)`,
`find_elements(**query**)` (text/desc/id contains, returns centers),
`tap(**x**,**y**)`, `tap_element(**query**, index?)` (finds then taps its center — still a real touch),
`double_tap`, `long_press(**x**,**y**,duration_ms?)`, `swipe(**x1**,**y1**,**x2**,**y2**,duration_ms?)`,
`scroll(**direction**, x?, y?, distance?)` (up/down/left/right as a swipe from screen center by 60%),
`drag(**x1**,**y1**,**x2**,**y2**,duration_ms?)`, `pinch(**x**,**y**,**direction** in|out)`,
`type_text(**text**, x?, y?, clear?, submit?)`, `press_key(**key**)`,
`open_app(**name**)`, `list_apps(query?)`, `current_app`, `wait(**ms** ≤ 10000)`,
`list_files`, `file_info`, `move_files`, `copy_files`, `make_dir`, `delete_files`,
`set_clipboard(**text**)`, `start_recording`, `stop_recording`.
Every action tool accepts `screenshot_after?: boolean` (default false) → appends a fresh screenshot to the
result (saves a round-trip). Descriptions must be precise, written for an LLM, in English.

---

## 4. Connectivity

### Local (default, zero config)
URL `http://{wlan IPv4}:{port}/mcp/{token}`. Detect IP via `ConnectivityManager` link properties of the
active Wi-Fi/Ethernet network (also handle hotspot `ap0`/`swlan0`). If no LAN, show "Not on Wi-Fi".

### Remote ("الوصول من الخارج" toggle) — SSH reverse tunnel, pure Kotlin
`TunnelManager` uses JSch (`com.github.mwiede:jsch`) to open a session and `setPortForwardingR`:
* Provider **localhost.run** (default): host `localhost.run`, port 22, user `nokey`, no auth,
  remote `80 → 127.0.0.1:{port}`. Parse the public `https://*.lhr.life` URL from the session's channel output
  (open a shell channel and read stdout; the URL is printed there).
* Provider **pinggy**: host `a.pinggy.io`, port 443, user `a`/`tcp` per their free docs, remote `0 → localhost:{port}`;
  parse `https://*.pinggy.link` URL from output. (Free tier rotates every 60 min; reconnect.)
* Host key: accept-new (StrictHostKeyChecking=no) — note in DECISIONS.md.
* Keepalive 15 s; on disconnect auto-reconnect with backoff 2,4,8,…,60 s; URL may change → UI animates the new URL in and
  shows a toast "Link changed — re-share it".
* Public URL shown = `{https url}/mcp/{token}`.
* UI note (small, honest): "Traffic passes through {provider}. Your secret token protects access."

Provider is pluggable (interface `TunnelProvider { connect(localPort): Flow<TunnelState> }`).

### Connect sheet (copy-ready snippets with copy buttons)
* Claude Code: `claude mcp add --transport http hands {url}`
* Generic JSON (Cursor, etc.): `{"mcpServers":{"hands":{"type":"http","url":"{url}"}}}`
* Claude.ai: "Settings → Connectors → Add custom connector → paste the URL" (remote URL only, needs HTTPS).
* QR code of the URL.

---

## 5. Service lifecycle & safety

* `HandsService` foreground, `foregroundServiceType="specialUse"` (+ `mediaProjection` only while recording),
  manifest `<property android:name="android.app.PROPERTY_SPECIAL_USE_FGS_SUBTYPE" android:value="Local MCP server for AI device control"/>`.
  Partial wakelock + Wi-Fi lock (high perf) while running.
* Persistent notification: title "Hands is active" / "أيدي تعمل", text = local/remote state + last action,
  actions: **Stop** (kills server, tunnel, recording) and **Copy link**.
* Setup is once: permissions persist; token persists; server can auto-start on app launch if it was running
  (setting "Keep running", default on). Do NOT auto-start on boot (security).
* Token regenerate button (invalidates old links immediately).
* Permissions needed: INTERNET, ACCESS_NETWORK_STATE, ACCESS_WIFI_STATE, FOREGROUND_SERVICE,
  FOREGROUND_SERVICE_SPECIAL_USE, FOREGROUND_SERVICE_MEDIA_PROJECTION, POST_NOTIFICATIONS, WAKE_LOCK,
  MANAGE_EXTERNAL_STORAGE, REQUEST_IGNORE_BATTERY_OPTIMIZATIONS, QUERY_ALL_PACKAGES (or `<queries>`; prefer `<queries>`).

---

## 6. Live view for the human (nice-to-have, implement after everything else works)
`GET /live/{token}` → HTML page with `<img src="/live/{token}/stream">`, which is
`multipart/x-mixed-replace` MJPEG at ~1 fps using accessibility screenshots (shares the rate limiter with the
`screenshot` tool), plus the touch indicators rendered on top by the page from a small `/live/{token}/events`
long-poll. Link shown in the Connect sheet as "Watch live".

---

## 7. Visual design — "dark glass"

Derived from the user's reference app. **Do not invent a different style.**

### Color tokens
| Token | Value | Use |
|---|---|---|
| bg | `#0D0D0E` | window |
| bgGlow | `#1C1C1E` | center of radial gradient on bg |
| surface | `#161617` @ 92% | cards, sheets |
| surfaceRaised | `#1E1E20` | pressed / nested |
| stroke | `#FFFFFF` @ 8% | 1dp borders on every card/pill/circle |
| strokeStrong | `#FFFFFF` @ 14% | focused / active borders |
| textPrimary | `#F2F1EE` | |
| textSecondary | `#8E8E93` | labels |
| textTertiary | `#5C5C61` | hints |
| pill | `#EFEDE7` | selected segment, primary button (text on it `#111111`) |
| success | `#34D27B` | status dot, checks |
| warning | `#F5B14C` | |
| danger | `#FF5D5D` | stop |
| glowCool | `#6C8CFF` @ 18% | one of the drifting background glows (subtle) |

### Background (`AnimatedBackground`)
1. Solid `bg`.
2. Large radial gradient `bgGlow → bg` centered slightly above middle.
3. Two or three soft light blobs (radial gradients, white @ 4–6% and glowCool), 300–500dp, drifting slowly on
   infinite transitions (period 18–26 s, ease-in-out), so the background is alive but calm.
4. Film-grain: a 256×256 noise bitmap generated once at startup (random luminance, alpha ~5%), tiled with
   `ImageShader(TileMode.Repeated)`. Static (no flicker).

### Shapes & spacing
Cards radius 28dp, sheet radius 32dp top & bottom (floating sheet with 12dp side margin like the reference),
pills fully rounded, circle buttons 56dp with 1dp stroke. Screen padding 20dp, card padding 20dp, gap 14dp.

### Type
Bundle **IBM Plex Sans Arabic** (OFL, from github.com/google/fonts `ofl/ibmplexsansarabic/`) weights 400, 500, 600, 700
as `res/font`. Scale: display 34/700, title 26/700, headline 20/600, body 16/400, label 14/500, caption 13/400.
Latin model names/URLs use the same family (it has Latin). Monospace for URLs/tokens: system `FontFamily.Monospace`.

### Components (match the reference)
* **Top bar**: a rounded pill container (stroke) with app icon + name on the start side, `PillSegmented`
  ("التحكم" / "السجل") in the middle, circle menu button on the end. Exactly like the reference header.
* **PillSegmented**: track = stroke-outlined pill; selected = `pill` color capsule that **slides with a spring**
  between options (shared indicator, not per-item fade); text color crossfades.
* **GlassCard**: surface + stroke + radius 28; label (secondary) above value (primary, large). Stat tiles in a
  2-column grid like the "Performance" screen.
* **CircleIconButton**: 56dp outlined circle, icon 22dp.
* **PrimaryPill**: full-width `pill` button, 56dp tall, text `#111` 600.
* **Toggle**: track dark with stroke, thumb grey `#BDBDBD` → when on, track `pill`, thumb `#111` — spring.
* **Bottom sheets**: floating, rounded 32dp, drag handle, title on start, circle close button on end;
  the content behind blurs (`Modifier.blur(24.dp)` on API 31+, darker scrim fallback on 30) and scales to 0.96.
* **StatusDot**: 8dp green dot with a slow pulse halo.

### Screens
1. **Onboarding** (first run or when something required is missing): a vertical stack of permission cards that
   enter with stagger. Required: Accessibility. Recommended: Notifications, Battery unrestricted. Optional: All-files
   access. Each card: icon in circle, title, one-line why, trailing button "Grant" → when granted the button morphs
   into a green check (animated path draw) and the card border briefly glows green. Re-check on `ON_RESUME`.
   Bottom PrimaryPill "Continue" enabled when required ones are done.
2. **Home ("التحكم")**:
   * **PowerOrb** center-top: 200dp circle. Off = outlined, dim. On = off-white core with a breathing glow
     (scale 1→1.04, glow alpha pulse, 2.8 s) and two concentric rings slowly expanding outward. Tap toggles server
     with a satisfying morph (spring scale + color tween + haptic). Label under it: "متوقف / يعمل".
   * **Connection card**: PillSegmented "محلي / خارجي". Shows the URL in monospace inside a nested rounded box,
     with CopyButton (copy icon morphs into check for 1.5 s) and QR button (opens sheet). Remote tab has the
     tunnel toggle + state line (connecting… shimmer / connected with green dot / error with retry).
   * **Stats grid** (2×2 GlassCards): Actions this session, Connected clients (requests in last 60 s), Last action,
     Uptime — numbers animate (`animateIntAsState`).
   * "How to connect" text button → Connect sheet.
3. **Activity ("السجل")**: live list of tool calls. Each row: small circle icon per tool type, tool name, args
   summary, relative time, duration, ok/error dot. New rows slide in from top with spring + fade; the newest row
   glows briefly. Empty state: a gentle animated hand/ripple illustration + "Waiting for the AI…".
   Tapping a screenshot-type row shows the thumbnail (keep last 20 thumbnails in memory, 360px).
   Recording control here too: "Record session" pill → red pulsing dot when recording; link to open the video.
4. **Settings sheet** (menu button): port, touch indicators, keep running, tunnel provider, screenshot quality
   (max side 1080/1600/2400), regenerate token (confirm), language (System/العربية/English), about.

### Motion rules (the app must never feel static)
* All state changes animate; nothing pops. Default spring `dampingRatio=0.82, stiffness=380`.
* Enter: fade + 12dp rise + slight scale 0.98→1, stagger 45 ms per item.
* Press: every clickable scales to 0.96 with spring and returns; light haptic on primary actions.
* Screen switch between tabs: horizontal slide (respecting RTL direction) + fade.
* Sheets: spring slide-up + background blur/scale animated together.
* Use `AnimatedContent`, `animate*AsState`, `updateTransition`, `rememberInfiniteTransition`; keep 60 fps — no
  recomposition of the whole screen per frame (read animated values in draw/graphicsLayer lambdas).
* Respect system "Remove animations" (`Settings.Global.ANIMATOR_DURATION_SCALE == 0` → durations 0, no infinite loops).

### App icon (adaptive + monochrome)
Background: `#111112` with a soft radial glow (`#2A2A2E` center). Foreground vector: an off-white (`#EFEDE7`)
fingertip-touch mark — a solid dot with two concentric thinning rings (like the tap indicator), slightly above
center, with a faint cool glow (`#6C8CFF` @ 25%) behind it, echoing the reference icon's glow. Provide
`ic_launcher_monochrome` for themed icons. Also export a 512×512 PNG to `hands/docs/icon-512.png`.

---

## 8. Strings
All user-facing strings in `values/strings.xml` (en) and `values-ar/strings.xml` (ar). The Arabic must be natural
Gulf-friendly MSA, short, warm — not machine-translated. `android:supportsRtl="true"`.

## 9. Quality bar
* Unit tests (JVM): coordinate mapping, token auth compare, JSON-RPC dispatch (initialize/tools/list/tools/call
  with a fake device), path canonicalization (no escape from root), fuzzy app matching, tunnel URL parsing.
* `./gradlew lint testDebugUnitTest assembleRelease` passes.
* Compose screenshot tests with **Roborazzi** (Robolectric) for Onboarding, Home (off/on), Activity (with rows),
  Connect sheet — PNGs saved to `hands/docs/screens/` so the design can be reviewed without a device.
* No crash when: accessibility off, no Wi-Fi, tunnel host unreachable, permission revoked mid-session,
  screenshot rate limited, FLAG_SECURE window.
