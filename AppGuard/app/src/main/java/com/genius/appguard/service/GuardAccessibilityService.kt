package com.genius.appguard.service

import android.accessibilityservice.AccessibilityService
import android.content.Intent
import android.content.res.Configuration
import android.view.accessibility.AccessibilityEvent
import com.genius.appguard.appContainer

/**
 * Entry point the system binds to once the user enables AppGuard under
 * Settings ▸ Accessibility. Everything interesting lives in [GuardEngine].
 */
class GuardAccessibilityService : AccessibilityService() {

    private var engine: GuardEngine? = null

    override fun onServiceConnected() {
        super.onServiceConnected()
        engine?.stop()
        engine = GuardEngine(this, appContainer.rules).also { it.start() }
        GuardBridge.onServiceConnected()
    }

    override fun onAccessibilityEvent(event: AccessibilityEvent) {
        engine?.onEvent(event)
    }

    override fun onConfigurationChanged(newConfig: Configuration) {
        super.onConfigurationChanged(newConfig)
        engine?.requestScan()
    }

    override fun onInterrupt() = Unit

    override fun onUnbind(intent: Intent?): Boolean {
        shutdown()
        return super.onUnbind(intent)
    }

    override fun onDestroy() {
        shutdown()
        super.onDestroy()
    }

    private fun shutdown() {
        engine?.stop()
        engine = null
        GuardBridge.onServiceDisconnected()
    }
}
