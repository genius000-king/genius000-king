package app.hands.ui

import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.core.spring
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.slideInHorizontally
import androidx.compose.animation.slideOutHorizontally
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.activity.compose.BackHandler
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.unit.LayoutDirection
import app.hands.ui.screens.SettingsScreen
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.unit.dp
import app.hands.R
import app.hands.ui.components.AnimatedBackground
import app.hands.ui.components.HandsSheet
import app.hands.ui.components.SheetBackdrop
import app.hands.ui.screens.ConnectSheetContent
import app.hands.ui.screens.HandsToast
import app.hands.ui.screens.LogSheetContent
import app.hands.ui.screens.MainScreen
import app.hands.ui.screens.OnboardingScreen

/** Whole app UI as a pure function of [UiState] (so screenshot tests can render any state). */
@Composable
fun AppRoot(
    state: UiState,
    actions: UiActions,
    toast: String? = null,
    onToastDone: () -> Unit = {},
    initialSheet: SheetKind? = null,
    initialOnboardingStep: Int = -1,
    initialSettings: Boolean = false,
    initialAdvancedOpen: Boolean = false,
    initialCopied: Boolean = false,
) {
    var sheet by remember { mutableStateOf(initialSheet) }
    var lastSheet by remember { mutableStateOf(initialSheet ?: SheetKind.Connect) }
    var sheetProgress by remember { mutableFloatStateOf(0f) }
    var inSettings by remember { mutableStateOf(initialSettings) }
    val rtl = LocalLayoutDirection.current == LayoutDirection.Rtl
    fun open(k: SheetKind) { lastSheet = k; sheet = k }

    AnimatedBackground {
        Box(Modifier.fillMaxSize()) {
            SheetBackdrop({ sheetProgress }) {
                if (state.settings.loaded) AnimatedContent(
                    if (state.showOnboarding) 0 else if (inSettings) 2 else 1,
                    transitionSpec = {
                        // settings slides in from the end side (mirrored in RTL); leaving it slides back out
                        val dir = (if (targetState > initialState) 1 else -1) * (if (rtl) -1 else 1)
                        (fadeIn(tween(240)) + slideInHorizontally(spring(0.9f, 380f)) { dir * it / 3 }) togetherWith
                            (fadeOut(tween(160)) + slideOutHorizontally(tween(220)) { -dir * it / 3 })
                    },
                    label = "root",
                ) { screen ->
                    when (screen) {
                        0 -> OnboardingScreen(state, actions, initialStep = initialOnboardingStep)
                        2 -> {
                            BackHandler { inSettings = false }
                            SettingsScreen(
                                state, actions, { inSettings = false }, { open(SheetKind.Connect) }, { open(SheetKind.Log) },
                                Modifier.fillMaxSize().statusBarsPadding().navigationBarsPadding(), initialAdvancedOpen,
                            )
                        }
                        else -> MainScreen(
                            state, actions, { inSettings = true }, { open(SheetKind.Log) },
                            Modifier.fillMaxSize().statusBarsPadding().navigationBarsPadding(), initialCopied,
                        )
                    }
                }
            }
            HandsSheet(
                visible = sheet != null,
                title = stringResource(when (lastSheet) { SheetKind.Connect -> R.string.connect_title; SheetKind.Log -> R.string.log_title }),
                onDismiss = { sheet = null },
                onProgress = { sheetProgress = it },
            ) {
                when (lastSheet) {
                    SheetKind.Connect -> ConnectSheetContent(state, actions)
                    SheetKind.Log -> LogSheetContent(state, actions)
                }
            }
            HandsToast(toast, onToastDone)
        }
    }
}
