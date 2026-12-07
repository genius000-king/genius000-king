package com.genius.appguard.data

import com.genius.appguard.domain.model.BlockRule
import com.genius.appguard.domain.model.NodeSignature
import com.genius.appguard.domain.model.OverlayShape
import com.genius.appguard.domain.model.OverlayStyle
import com.genius.appguard.domain.model.RelativeRect
import com.genius.appguard.domain.model.ShieldColor
import org.junit.Assert.assertEquals
import org.junit.Test

class RuleSerializationTest {
    @Test fun `rule survives a json round trip`() {
        val rule = BlockRule(
            id = "1", packageName = "com.whatsapp", appLabel = "WhatsApp", name = "زر المكالمة",
            signature = NodeSignature("com.whatsapp:id/call", "android.widget.ImageButton", null, "Call", listOf(0, 1, 2), RelativeRect(0.8f, 0.02f, 0.9f, 0.06f)),
            style = OverlayStyle(OverlayShape.CROSS, ShieldColor.AMBER, 0.5f, 8, "ممنوع", showMessage = true, vibrate = false),
            matchAll = true, blockedCount = 3,
        )
        val json = JsonRuleRepository.json
        val text = json.encodeToString(BlockRule.serializer(), rule)
        assertEquals(rule, json.decodeFromString(BlockRule.serializer(), text))
    }

    @Test fun `unknown fields from a newer version are ignored`() {
        val text = """{"id":"x","packageName":"p","appLabel":"P","name":"n","signature":{"viewId":"p:id/a"},"futureField":42}"""
        val rule = JsonRuleRepository.json.decodeFromString(BlockRule.serializer(), text)
        assertEquals("p:id/a", rule.signature.viewId)
        assertEquals(OverlayStyle(), rule.style)
    }
}
