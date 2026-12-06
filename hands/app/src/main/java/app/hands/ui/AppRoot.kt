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
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp
import app.hands.R
import app.hands.ui.components.AnimatedBackground
import app.hands.ui.components.HandsSheet
import app.hands.ui.components.SheetBackdrop
import app.hands.ui.screens.ActivityScreen
import app.hands.ui.screens.ConnectSheetContent
import app.hands.ui.screens.HandsToast
import app.hands.ui.screens.HomeScreen
import app.hands.ui.screens.OnboardingScreen
import app.hands.ui.screens.QrSheetContent
import app.hands.ui.screens.SettingsSheetContent
import app.hands.ui.screens.TopBar

/** Whole app UI as a pure function of [UiState] (so screenshot tests can render any state). */
@Composable
fun AppRoot(
    state: UiState,
    actions: UiActions,
    toast: String? = null,
    onToastDone: () -> Unit = {},
    initialTab: Int = 0,
    initialSheet: SheetKind? = null,
    initialConnTab: Int = 0,
) {
    var tab by rememberSaveable { mutableIntStateOf(initialTab) }
    var sheet by remember { mutableStateOf(initialSheet) }
    var lastSheet by remember { mutableStateOf(initialSheet ?: SheetKind.Connect) }
    var sheetProgress by remember { mutableFloatStateOf(0f) }
    val rtl = LocalLayoutDirection.current == LayoutDirection.Rtl

    AnimatedBackground {
        Box(Modifier.fillMaxSize()) {
            SheetBackdrop({ sheetProgress }) {
                if (state.settings.loaded) AnimatedContent(
                    state.showOnboarding,
                    transitionSpec = { (fadeIn(tween(260)) + slideInHorizontally(spring(0.85f, 380f)) { it / 10 }) togetherWith fadeOut(tween(160)) },
                    label = "root",
                ) { onboarding ->
                    if (onboarding) OnboardingScreen(state, actions)
                    else Column(Modifier.fillMaxSize().statusBarsPadding().navigationBarsPadding().padding(top = 12.dp)) {
                        Box(Modifier.padding(horizontal = 14.dp)) { TopBar(tab, { tab = it }, { lastSheet = SheetKind.Settings; sheet = SheetKind.Settings }) }
                        Box(Modifier.padding(top = 10.dp).weight(1f)) {
                            AnimatedContent(
                                tab,
                                transitionSpec = {
                                    val dir = (if (targetState > initialState) 1 else -1) * (if (rtl) -1 else 1)
                                    (slideInHorizontally(spring(0.9f, 380f)) { dir * it / 3 } + fadeIn(tween(220))) togetherWith
                                        (slideOutHorizontally(tween(200)) { -dir * it / 3 } + fadeOut(tween(140)))
                                },
                                label = "tabs",
                            ) { t ->
                                if (t == 0) HomeScreen(state, actions, { lastSheet = it; sheet = it }, initialConnTab = initialConnTab)
                                else ActivityScreen(state, actions)
                            }
                        }
                    }
                }
            }
            HandsSheet(
                visible = sheet != null,
                title = stringResource(when (lastSheet) { SheetKind.Connect -> R.string.connect_title; SheetKind.Settings -> R.string.settings_title; SheetKind.Qr -> R.string.conn_qr }),
                onDismiss = { sheet = null },
                onProgress = { sheetProgress = it },
            ) {
                when (lastSheet) {
                    SheetKind.Connect -> ConnectSheetContent(state, actions)
                    SheetKind.Settings -> SettingsSheetContent(state, actions)
                    SheetKind.Qr -> QrSheetContent(state, actions)
                }
            }
            HandsToast(toast, onToastDone)
        }
    }
}
