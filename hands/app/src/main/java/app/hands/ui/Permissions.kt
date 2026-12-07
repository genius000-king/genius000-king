package app.hands.ui

import android.Manifest
import android.content.ComponentName
import android.content.Context
import android.content.pm.PackageManager
import android.os.Build
import android.os.Environment
import android.os.PowerManager
import android.provider.Settings
import app.hands.device.HandsAccessibilityService

object Permissions {
    fun read(ctx: Context): Perms = Perms(
        accessibility = accessibilityEnabled(ctx),
        notifications = Build.VERSION.SDK_INT < 33 ||
            ctx.checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) == PackageManager.PERMISSION_GRANTED,
        battery = (ctx.getSystemService(Context.POWER_SERVICE) as PowerManager).isIgnoringBatteryOptimizations(ctx.packageName),
        files = Environment.isExternalStorageManager(),
        keyboard = runCatching { app.hands.device.AndroidIme.isEnabled(ctx) }.getOrDefault(false),
    )

    fun accessibilityEnabled(ctx: Context): Boolean {
        if (HandsAccessibilityService.instance.value != null) return true
        val me = ComponentName(ctx, HandsAccessibilityService::class.java).flattenToString()
        val enabled = Settings.Secure.getString(ctx.contentResolver, Settings.Secure.ENABLED_ACCESSIBILITY_SERVICES) ?: return false
        return enabled.split(':').any { it.equals(me, ignoreCase = true) }
    }
}
