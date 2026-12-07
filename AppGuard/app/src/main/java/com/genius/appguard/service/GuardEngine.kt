package com.genius.appguard.service

import android.accessibilityservice.AccessibilityService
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
    @Volatile private var picking = false

    fun start() {
        scope.launch {
            combine(repository.rules, repository.settings, GuardBridge.pickRequest) { rules, settings, pick ->
                val active = if (settings.protectionEnabled) rules.filter { it.enabled }.map { it.packageName } else emptyList()
                (active + listOfNotNull(pick?.packageName)).toSet()
            }.collect {
                watchedPackages = it
                requestScan()
            }
        }
        scope.launch(scanDispatcher) {
            for (ignored in requests) {
                try {
                    scanAndRender()
                } catch (t: Throwable) {
                    Log.e(TAG, "scan failed", t)
                }
                delay(MIN_SCAN_GAP_MS)
            }
        }
        scope.launch {
            while (isActive) {
                delay(HEARTBEAT_MS)
                if (overlays.hasShields || overlays.isCapsuleShown) requestScan()
            }
        }
    }

    fun stop() {
        overlays.destroy()
        scope.cancel()
    }

    fun onEvent(event: AccessibilityEvent) {
        when (event.eventType) {
            AccessibilityEvent.TYPE_WINDOWS_CHANGED,
            AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED -> requestScan()
            else -> if (event.packageName?.toString() in watchedPackages) requestScan()
        }
    }

    fun requestScan() {
        requests.trySend(Unit)
    }

    // ------------------------------------------------------------------ tracking

    private suspend fun scanAndRender() {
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

        withContext(Dispatchers.Main) {
            if (picking) return@withContext
            overlays.renderShields(specs)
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
        private const val MIN_SCAN_GAP_MS = 32L
        private const val HEARTBEAT_MS = 700L
        private const val MIN_SIDE_PX = 4
    }
}
