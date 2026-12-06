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
import app.hands.ui.screens.SettingsSheetContent

/** Whole app UI as a pure function of [UiState] (so screenshot tests can render any state). */
@Composable
fun AppRoot(
    state: UiState,
    actions: UiActions,
    toast: String? = null,
    onToastDone: () -> Unit = {},
    initialSheet: SheetKind? = null,
    initialOnboardingStep: Int = -1,
) {
    var sheet by remember { mutableStateOf(initialSheet) }
    var lastSheet by remember { mutableStateOf(initialSheet ?: SheetKind.Connect) }
    var sheetProgress by remember { mutableFloatStateOf(0f) }
    fun open(k: SheetKind) { lastSheet = k; sheet = k }

    AnimatedBackground {
        Box(Modifier.fillMaxSize()) {
            SheetBackdrop({ sheetProgress }) {
                if (state.settings.loaded) AnimatedContent(
                    state.showOnboarding,
                    transitionSpec = { (fadeIn(tween(260)) + slideInHorizontally(spring(0.85f, 380f)) { it / 10 }) togetherWith fadeOut(tween(160)) },
                    label = "root",
                ) { onboarding ->
                    if (onboarding) OnboardingScreen(state, actions, initialStep = initialOnboardingStep)
                    else MainScreen(state, actions, ::open, Modifier.fillMaxSize().statusBarsPadding().navigationBarsPadding().padding(top = 8.dp))
                }
            }
            HandsSheet(
                visible = sheet != null,
                title = stringResource(when (lastSheet) { SheetKind.Connect -> R.string.connect_title; SheetKind.Settings -> R.string.settings_title; SheetKind.Log -> R.string.log_title }),
                onDismiss = { sheet = null },
                onProgress = { sheetProgress = it },
            ) {
                when (lastSheet) {
                    SheetKind.Connect -> ConnectSheetContent(state, actions)
                    SheetKind.Settings -> SettingsSheetContent(state, actions)
                    SheetKind.Log -> LogSheetContent(state, actions)
                }
            }
            HandsToast(toast, onToastDone)
        }
    }
}
