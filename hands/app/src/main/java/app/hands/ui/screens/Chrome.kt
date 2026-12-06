package app.hands.ui.screens

import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.core.spring
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.slideInVertically
import androidx.compose.animation.slideOutVertically
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxScope
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.State
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.produceState
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.unit.dp
import app.hands.R
import app.hands.ui.LocalNowOverride
import app.hands.ui.components.AppMark
import app.hands.ui.components.CircleIconButton
import app.hands.ui.components.HandsIcons
import app.hands.ui.components.PillSegmented
import app.hands.ui.theme.HandsColors
import app.hands.ui.theme.HandsShapes
import app.hands.ui.theme.HandsType
import kotlinx.coroutines.delay

/** Wall clock that ticks every [tickMs]; fixed when a screenshot test overrides it. Read only in small leaf composables. */
@Composable
fun rememberNowMs(tickMs: Long = 1000): State<Long> {
    val o = LocalNowOverride.current
    if (o != null) return remember(o) { mutableLongStateOf(o) }
    return produceState(System.currentTimeMillis()) {
        while (true) { delay(tickMs); value = System.currentTimeMillis() }
    }
}

/** Rounded container: app mark + name (start), tab pill (middle), circle menu button (end) - like the reference header. */
@Composable
fun TopBar(tab: Int, onTab: (Int) -> Unit, onMenu: () -> Unit, modifier: Modifier = Modifier) {
    Row(
        modifier
            .fillMaxWidth()
            .clip(HandsShapes.pill)
            .background(Color0.copy(alpha = 0.75f))
            .border(1.dp, HandsColors.stroke, HandsShapes.pill)
            .padding(horizontal = 10.dp, vertical = 8.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.SpaceBetween,
    ) {
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
            AppMark(38.dp)
            Text(stringResource(R.string.app_name), style = HandsType.headline.copy(fontSize = androidx.compose.ui.unit.TextUnit(20f, androidx.compose.ui.unit.TextUnitType.Sp)), maxLines = 1)
        }
        PillSegmented(listOf(stringResource(R.string.tab_control), stringResource(R.string.tab_activity)), tab, onTab, itemHeight = 38.dp)
        CircleIconButton(HandsIcons.Sliders, stringResource(R.string.menu_cd), onMenu, size = 46.dp)
    }
}

private val Color0 = androidx.compose.ui.graphics.Color(0xFF0D0D0E)

/** Glass toast that drops in from the top and leaves after ~3.2 s. */
@Composable
fun BoxScope.HandsToast(message: String?, onDone: () -> Unit) {
    var shown by remember { androidx.compose.runtime.mutableStateOf<String?>(null) }
    LaunchedEffect(message) {
        if (message != null) { shown = message; delay(3200); shown = null; onDone() }
    }
    Box(Modifier.align(Alignment.TopCenter).statusBarsPadding().padding(top = 8.dp)) {
        AnimatedContent(
            shown,
            transitionSpec = {
                (slideInVertically(spring(0.8f, 380f)) { -it } + fadeIn(tween(160))) togetherWith (slideOutVertically(tween(200)) { -it } + fadeOut(tween(160)))
            },
            label = "toast",
        ) { m ->
            if (m != null) Box(
                Modifier
                    .clip(HandsShapes.pill)
                    .background(HandsColors.surfaceSolid)
                    .border(1.dp, HandsColors.strokeStrong, HandsShapes.pill)
                    .padding(horizontal = 20.dp, vertical = 12.dp),
            ) { Text(m, style = HandsType.label.copy(color = HandsColors.textPrimary)) }
        }
    }
}
