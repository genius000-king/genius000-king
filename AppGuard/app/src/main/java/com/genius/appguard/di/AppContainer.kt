package com.genius.appguard.di

import android.content.Context
import com.genius.appguard.data.InstalledAppsSource
import com.genius.appguard.data.JsonRuleRepository
import com.genius.appguard.domain.repository.RuleRepository
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import java.io.File

/** Manual dependency container: one instance per process, shared by the UI and the accessibility service. */
class AppContainer(context: Context) {
    val appScope = CoroutineScope(SupervisorJob() + Dispatchers.Default)
    val rules: RuleRepository = JsonRuleRepository(File(context.filesDir, "rules.json"))
    val apps = InstalledAppsSource(context)
}
