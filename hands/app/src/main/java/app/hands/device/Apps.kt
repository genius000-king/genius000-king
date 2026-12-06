package app.hands.device

import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager

/** Launchable app listing and fuzzy launching (SPEC §2.8). Needs a launcher <queries> entry. */
class Apps(private val context: Context) {
    private val pm: PackageManager get() = context.packageManager

    fun all(): List<AppEntry> {
        val i = Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER)
        return pm.queryIntentActivities(i, 0)
            .map { AppEntry(it.loadLabel(pm).toString(), it.activityInfo.packageName) }
            .distinctBy { it.packageName }
            .sortedBy { it.label.lowercase() }
    }

    fun list(query: String?): List<AppEntry> {
        val a = all()
        val q = query?.trim().orEmpty()
        if (q.isEmpty()) return a
        val nq = FuzzyMatch.normalize(q)
        return a.filter { FuzzyMatch.normalize(it.label).contains(nq) || it.packageName.contains(q, ignoreCase = true) }
    }

    /** Resolve [name] to an app: exact package, exact label, then fuzzy. */
    fun resolve(name: String): AppEntry? {
        val a = all()
        val best = FuzzyMatch.best(name, a.map { FuzzyMatch.Candidate(it.label, it.packageName) }) ?: return null
        return a.first { it.packageName == best.id }
    }

    fun launch(app: AppEntry) {
        val intent = pm.getLaunchIntentForPackage(app.packageName)
            ?: throw DeviceException("${app.label} (${app.packageName}) has no launchable activity")
        intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_RESET_TASK_IF_NEEDED)
        try {
            context.startActivity(intent)
        } catch (t: Throwable) {
            throw DeviceException("Could not launch ${app.label}: ${t.message}", t)
        }
    }
}
