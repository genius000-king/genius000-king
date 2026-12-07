package com.genius.appguard.ui.main

import android.widget.Toast
import androidx.activity.compose.BackHandler
import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.slideInHorizontally
import androidx.compose.animation.slideOutHorizontally
import androidx.compose.animation.togetherWith
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.platform.LocalContext
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.genius.appguard.ui.apps.AppsScreen
import com.genius.appguard.ui.components.AmbientBackground
import com.genius.appguard.ui.editor.RuleEditorScreen
import com.genius.appguard.ui.home.HomeScreen
import com.genius.appguard.ui.permissions.SystemScreens

/** Three places only: home ⇄ choose app, home ⇄ edit. Route kept as a saveable string. */
private const val HOME = "home"
private const val APPS = "apps"
private const val EDIT = "edit:"

@Composable
fun AppGuardRoot(vm: MainViewModel) {
    val context = LocalContext.current
    val state by vm.state.collectAsStateWithLifecycle()
    val apps by vm.apps.collectAsStateWithLifecycle()
    val createdRuleId by vm.createdRuleId.collectAsStateWithLifecycle()
    var route by rememberSaveable { mutableStateOf(HOME) }

    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) { vm.refresh(context) }
    // Back from the target app right after picking: jump straight to the new rule.
    LaunchedEffect(createdRuleId) {
        val id = createdRuleId ?: return@LaunchedEffect
        route = EDIT + id
        vm.consumeCreatedRule()
    }
    BackHandler(enabled = route != HOME) { route = HOME }

    AmbientBackground {
        AnimatedContent(
            targetState = route,
            transitionSpec = {
                val forward = targetState != HOME
                (fadeIn(tween(240)) + slideInHorizontally(tween(300)) { if (forward) -it / 5 else it / 5 }) togetherWith
                    (fadeOut(tween(160)) + slideOutHorizontally(tween(260)) { if (forward) it / 8 else -it / 8 })
            },
            label = "route",
        ) { r ->
            when {
                r == APPS -> AppsScreen(
                    apps = apps,
                    ruleCounts = state.allRules.groupingBy { it.packageName }.eachCount(),
                    onBack = { route = HOME },
                    onAppClick = { app ->
                        when {
                            !state.serviceConnected -> SystemScreens.openAccessibilitySettings(context)
                            vm.startPicking(context, app.packageName, app.label) -> route = HOME
                            else -> Toast.makeText(context, "تعذّر فتح التطبيق", Toast.LENGTH_SHORT).show()
                        }
                    },
                )
                r.startsWith(EDIT) -> {
                    val rule = state.allRules.firstOrNull { it.id == r.removePrefix(EDIT) }
                    if (rule == null) {
                        LaunchedEffect(Unit) { route = HOME }
                    } else {
                        RuleEditorScreen(
                            rule = rule,
                            onChange = vm::saveRuleSoon,
                            onBack = { route = HOME },
                            onDelete = { vm.deleteRule(rule.id); route = HOME },
                        )
                    }
                }
                else -> HomeScreen(
                    state = state,
                    onToggleProtection = vm::setProtection,
                    onToggleRule = { id, on -> vm.setRuleEnabled(id, on) },
                    onOpenRule = { route = EDIT + it.id },
                    onAdd = { route = APPS },
                    onCancelPick = vm::cancelPicking,
                )
            }
        }
    }
}
