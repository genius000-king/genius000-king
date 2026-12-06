package app.hands.ui

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.material3.Text
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import app.hands.ui.components.AnimatedBackground
import app.hands.ui.components.GlassCard
import app.hands.ui.components.HandsIcons
import app.hands.ui.components.PillSegmented
import app.hands.ui.components.PrimaryPill
import app.hands.ui.components.CircleIconButton
import app.hands.ui.components.HandsToggle
import app.hands.ui.components.StatusDot
import app.hands.ui.theme.HandsTheme
import app.hands.ui.theme.HandsType

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            HandsTheme {
                var seg by remember { mutableIntStateOf(0) }
                var on by remember { mutableStateOf(false) }
                AnimatedBackground {
                    Column(Modifier.fillMaxSize().statusBarsPadding().padding(20.dp)) {
                        Row { CircleIconButton(HandsIcons.Sliders, "menu", {}) }
                        PillSegmented(listOf("A", "B"), seg, { seg = it })
                        GlassCard { Text("Hands", style = HandsType.title); StatusDot(); HandsToggle(on, { on = it }) }
                        PrimaryPill("Continue", {})
                    }
                }
            }
        }
    }
}
