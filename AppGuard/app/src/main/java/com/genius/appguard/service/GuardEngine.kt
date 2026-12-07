package com.genius.appguard.service

import android.accessibilityservice.AccessibilityService
import android.graphics.Rect
import android.os.Build
import android.os.Handler
import android.os.Looper
import android.util.Log
import android.view.accessibility.AccessibilityEvent
import com.genius.appguard.domain.geometry.IntRect
import com.genius.appguard.domain.geometry.ShieldGeometry
import com.genius.appguard.domain.geometry.VisibleArea
import com.genius.appguard.domain.matching.NodeMatcher
import com.genius.appguard.domain.matching.NodeSnapshot
import com.genius.appguard.domain.model.BlockRule
import com.genius.appguard.domain.model.OverlayStyle
import com.genius.appguard.domain.repository.RuleRepository
import com.genius.appguard.service.overlay.OverlayController
import com.genius.appguard.service.overlay.ShieldSpec
import com.genius.appguard.service.picker.PickerSession
import com.genius.appguard.service.scan.ScanMode
import com.genius.appguard.service.scan.ScreenScan
import com.genius.appguard.service.scan.ScreenScanner
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlinx.coroutines.channels.Channel
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.util.UUID
import java.util.concurrent.atomic.AtomicLong

/**
 * The brain of the service.
 *
 *  events ──► conflated request ──► [scan thread] read windows + nodes, match rules, clip geometry
 *                                         │
 *                                         ▼
 *                               [main thread] move / add / remove shield windows
 *
 * Bursts of events (a chat scrolling produces dozens per second) collapse into one scan,
 * and scans never overlap. A slow heartbeat re-checks positions while shields are visible,
 * for apps that move things without reporting it.
 */
class GuardEngine(
    private val service: AccessibilityService,
    private val repository: RuleRepository,
) {
    @OptIn(ExperimentalCoroutinesApi::class)
    private val scanDispatcher = Dispatchers.Default.limitedParallelism(1)
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Main.immediate)
    private val scanner = ScreenScanner(service)
    private val requests = Channel<Unit>(Channel.CONFLATED)
    private val density = service.resources.displayMetrics.density

    private val overlays = OverlayController(service, ::onShieldTouched)

    @Volatile private var watchedPackages: Set<String> = emptySet()
    /** Packages that currently have at least one active rule (excludes the picker target). */
    @Volatile private var guardedPackages: Set<String> = emptySet()
    @Volatile private var picking = false

    private val main = Handler(Looper.getMainLooper())
    /** Incremented by every scan request; a scan remembers the number it started from. */
    private val requestSeq = AtomicLong(0)
    /** The curtain comes down once a scan that started after it went up has been rendered. */
    private var curtainUntilSeq = 0L
    private val curtainTimeout = Runnable { overlays.lowerCurtain(); curtainUntilSeq = 0 }

    fun start() {
        scope.launch {
            combine(repository.rules, repository.settings, GuardBridge.pickRequest) { rules, settings, pick ->
                val active = if (settings.protectionEnabled) rules.filter { it.enabled }.map { it.packageName }.toSet() else emptySet()
                active to (active + listOfNotNull(pick?.packageName))
            }.collect { (guarded, watched) ->
                guardedPackages = guarded
                watchedPackages = watched
                requestScan()
            }
        }
        scope.launch(scanDispatcher) {
            for (ignored in requests) {
                val seq = requestSeq.get()
                try {
                    scanAndRender(seq)
                } catch (t: Throwable) {
                    Log.e(TAG, "scan failed", t)
                }
                delay(MIN_SCAN_GAP_MS)
            }
        }
        scope.launch {
            while (isActive) {
                delay(HEARTBEAT_MS)
                if (overlays.hasShields || overlays.isCapsuleShown || foregroundGuarded) requestScan()
            }
        }
    }

    fun stop() {
        main.removeCallbacks(curtainTimeout)
        overlays.destroy()
        scope.cancel()
    }

    /** Main thread. Anything that must happen *before* the next scan is done here, synchronously. */
    fun onEvent(event: AccessibilityEvent) {
        val pkg = event.packageName?.toString()
        when (event.eventType) {
            AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED -> {
                // A new screen/dialog of a guarded app: block everything until shields are in place.
                if (pkg != null && pkg in guardedPackages && !picking) raiseCurtain()
                requestScan()
            }
            AccessibilityEvent.TYPE_WINDOWS_CHANGED -> requestScan()
            AccessibilityEvent.TYPE_VIEW_SCROLLED -> if (pkg in watchedPackages) {
                coverScroll(event)
                requestScan()
            }
            AccessibilityEvent.TYPE_VIEW_CLICKED,
            AccessibilityEvent.TYPE_VIEW_LONG_CLICKED -> if (pkg != null && pkg in guardedPackages && !picking) catchLeak(event, pkg)
            else -> if (pkg in watchedPackages) requestScan()
        }
    }

    fun requestScan() {
        requestSeq.incrementAndGet()
        requests.trySend(Unit)
    }

    // ------------------------------------------------------------------ fail-closed layers

    @Volatile private var foregroundGuarded = false

    private fun raiseCurtain() {
        val (sw, sh) = ScreenMetrics.size(service)
        overlays.raiseCurtain(IntRect(0, 0, sw, sh))
        curtainUntilSeq = requestSeq.get() + 1 // the requestScan() that follows
        main.removeCallbacks(curtainTimeout)
        main.postDelayed(curtainTimeout, CURTAIN_MAX_MS)
    }

    private fun coverScroll(event: AccessibilityEvent) {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.P || !overlays.hasShields) return
        val dx = event.scrollDeltaX
        val dy = event.scrollDeltaY
        if (dx == 0 && dy == 0) return
        val source = try { event.source } catch (t: Throwable) { null } ?: return
        val r = Rect().also { source.getBoundsInScreen(it) }
        // Content moves opposite to the scroll position change.
        overlays.coverScroll(IntRect(r.left, r.top, r.right, r.bottom), -dx, -dy)
    }

    /** Last line of defence: a click on a protected element got through — undo it immediately. */
    private fun catchLeak(event: AccessibilityEvent, pkg: String) {
        val source = try { event.source } catch (t: Throwable) { null } ?: return
        val node = scanner.snapshotOf(source)
        val rule = repository.rules.value.firstOrNull {
            it.enabled && it.undoLeaks && it.packageName == pkg && NodeMatcher.isProtectedElement(it.signature, node, it.matchAll)
        } ?: return
        service.performGlobalAction(AccessibilityService.GLOBAL_ACTION_BACK)
        Log.w(TAG, "Leaked tap on ${rule.name} undone")
        onShieldTouched(rule.id, node.bounds)
        requestScan()
    }

    // ------------------------------------------------------------------ tracking

    private suspend fun scanAndRender(seq: Long) {
        val settings = repository.settings.value
        val rules = if (settings.protectionEnabled) repository.rules.value.filter { it.enabled } else emptyList()
        val pick = GuardBridge.pickRequest.value

        val targets = HashMap<String, ScanMode>()
        for ((pkg, pkgRules) in rules.groupBy { it.packageName }) {
            val ids = pkgRules.mapNotNull { it.signature.viewId?.takeIf { id -> id.isNotBlank() } }
            targets[pkg] = if (ids.size == pkgRules.size) ScanMode.ByIds(ids.toSet()) else ScanMode.FullTree
        }
        if (pick != null) targets.putIfAbsent(pick.packageName, ScanMode.ByIds(emptySet()))

        val scan = scanner.scan(targets)
        val (sw, sh) = ScreenMetrics.size(service)
        val specs = buildShields(scan, rules, sw, sh)
        val showCapsule = pick != null && pick.packageName in scan.foregroundPackages
        val guardedOnScreen = scan.windows.filter { it.packageName in guardedPackages }
        foregroundGuarded = guardedOnScreen.isNotEmpty()
        val spare = rules.count { r -> guardedOnScreen.any { it.packageName == r.packageName } }

        withContext(Dispatchers.Main) {
            if (picking) return@withContext
            overlays.renderShields(specs)
            overlays.prewarm(spare)
            if (curtainUntilSeq != 0L && seq >= curtainUntilSeq) {
                curtainUntilSeq = 0
                main.removeCallbacks(curtainTimeout)
                overlays.lowerCurtain()
            }
            if (showCapsule && pick != null) {
                overlays.showCapsule(pick.appLabel, onSelect = ::startPicking, onCancel = GuardBridge::cancelPick)
            } else {
                overlays.hideCapsule()
            }
        }
    }

    private fun buildShields(scan: ScreenScan, rules: List<BlockRule>, sw: Int, sh: Int): List<ShieldSpec> {
        val specs = ArrayList<ShieldSpec>()
        scan.windows.forEachIndexed { windowIndex, window ->
            for (rule in rules) {
                if (rule.packageName != window.packageName) continue
                val matches = NodeMatcher.match(rule.signature, window.nodes, sw, sh, rule.matchAll)
                matches.forEachIndexed { i, node ->
                    val rect = shieldRect(node.bounds, window.bounds, window.occluders, rule.style) ?: return@forEachIndexed
                    specs += ShieldSpec("${rule.id}#$windowIndex#$i", rule.id, rect, rule.style)
                }
            }
        }
        return specs
    }

    private fun shieldRect(element: IntRect, windowBounds: IntRect, occluders: List<IntRect>, style: OverlayStyle): IntRect? {
        val visible = VisibleArea.compute(element, windowBounds, occluders) ?: return null
        if (visible.width < MIN_SIDE_PX || visible.height < MIN_SIDE_PX) return null
        val padded = ShieldGeometry.shieldRect(visible, (style.paddingDp * density).toInt(), windowBounds)
        // Padding must not creep over the keyboard or another window either.
        val cleaned = VisibleArea.compute(padded, windowBounds, occluders)
        return if (cleaned != null && cleaned.contains(visible)) cleaned else visible
    }

    private fun onShieldTouched(ruleId: String, rect: IntRect) {
        val rule = repository.rules.value.firstOrNull { it.id == ruleId } ?: return
        if (rule.style.showMessage && rule.style.message.isNotBlank()) overlays.showMessage(rule.style.message, rect)
        scope.launch { repository.recordBlockedAttempt(ruleId) }
    }

    // ------------------------------------------------------------------ picking

    private fun startPicking() {
        val pick = GuardBridge.pickRequest.value ?: return
        picking = true
        overlays.lowerCurtain()
        overlays.hideCapsule()
        overlays.clearShields()
        scope.launch {
            val session = withContext(scanDispatcher) {
                // Let the capsule disappear first so it is not part of what the user sees.
                delay(60)
                val scan = scanner.scan(mapOf(pick.packageName to ScanMode.FullTree))
                val (sw, sh) = ScreenMetrics.size(service)
                val nodes = scan.windows.flatMap { w ->
                    w.nodes.mapNotNull { n ->
                        VisibleArea.compute(n.bounds, w.bounds, w.occluders)?.let { visible -> n.copy(bounds = visible) }
                    }
                }
                PickerSession(pick.packageName, pick.appLabel, nodes, sw, sh)
            }
            if (session.nodes.isEmpty()) {
                picking = false
                overlays.showMessage("تعذّرت قراءة هذه الشاشة، جرّب شاشة أخرى", IntRect(0, session.screenHeight / 2, session.screenWidth, session.screenHeight / 2 + 1))
                requestScan()
                return@launch
            }
            overlays.showPicker(session, onConfirm = { node -> confirmPick(session, node) }, onCancel = ::endPicking)
        }
    }

    private fun confirmPick(session: PickerSession, node: NodeSnapshot) {
        val rule = BlockRule(
            id = UUID.randomUUID().toString(),
            packageName = session.packageName,
            appLabel = session.appLabel,
            name = node.label?.take(40) ?: "عنصر في ${session.appLabel}",
            signature = NodeMatcher.signatureOf(node, session.screenWidth, session.screenHeight),
        )
        scope.launch {
            repository.upsert(rule)
            GuardBridge.onRuleCreated(rule.id)
            endPicking()
            overlays.showMessage("تم الحظر — عدّل الشكل من AppGuard", node.bounds, success = true)
        }
    }

    private fun endPicking() {
        overlays.hidePicker()
        picking = false
        requestScan()
    }

    companion object {
        private const val TAG = "AppGuard/Engine"
        /** Breathing room between back-to-back scans; events in between collapse into one. */
        private const val MIN_SCAN_GAP_MS = 8L
        /** Re-check positions this often while a guarded app is on screen (catches silent moves). */
        private const val HEARTBEAT_MS = 250L
        /** Never leave the user locked out if a scan stalls. */
        private const val CURTAIN_MAX_MS = 600L
        private const val MIN_SIDE_PX = 4
    }
}
