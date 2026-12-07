package app.hands.mcp

import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonElement
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive
import kotlinx.serialization.json.buildJsonObject
import kotlinx.serialization.json.put
import kotlinx.serialization.json.putJsonArray

/** Tiny JSON-Schema builder for tool input schemas. */
class Prop(val name: String, val schema: JsonObject)

fun num(name: String, desc: String) = Prop(name, buildJsonObject { put("type", "number"); put("description", desc) })
fun int(name: String, desc: String, min: Int? = null, max: Int? = null) = Prop(name, buildJsonObject {
    put("type", "integer"); put("description", desc); min?.let { put("minimum", it) }; max?.let { put("maximum", it) }
})
fun str(name: String, desc: String, enum: List<String>? = null) = Prop(name, buildJsonObject {
    put("type", "string"); put("description", desc)
    enum?.let { e -> putJsonArray("enum") { e.forEach { add(JsonPrimitive(it)) } } }
})
fun bool(name: String, desc: String) = Prop(name, buildJsonObject { put("type", "boolean"); put("description", desc) })
fun strArray(name: String, desc: String) = Prop(name, buildJsonObject {
    put("type", "array"); put("description", desc); put("items", buildJsonObject { put("type", "string") })
})
fun pairArray(name: String, desc: String) = Prop(name, buildJsonObject {
    put("type", "array"); put("description", desc)
    put("items", buildJsonObject {
        put("type", "object")
        put("properties", buildJsonObject {
            put("from", buildJsonObject { put("type", "string") })
            put("to", buildJsonObject { put("type", "string") })
        })
        putJsonArray("required") { add(JsonPrimitive("from")); add(JsonPrimitive("to")) }
    })
})

fun inputSchema(required: List<String> = emptyList(), vararg props: Prop): JsonObject = buildJsonObject {
    put("type", "object")
    put("properties", buildJsonObject { props.forEach { put(it.name, it.schema) } })
    put("required", JsonArray(required.map { JsonPrimitive(it) }))
}


fun strokesArray(name: String, desc: String) = Prop(name, buildJsonObject {
    put("type", "array"); put("description", desc)
    put("items", pointList())
})

fun pointList(desc: String? = null): JsonObject = buildJsonObject {
    put("type", "array"); desc?.let { put("description", it) }
    put("items", buildJsonObject {
        put("type", "array")
        put("items", buildJsonObject { put("type", "number") })
        put("minItems", 2); put("maxItems", 2)
    })
}

fun pointsArray(name: String, desc: String) = Prop(name, pointList(desc))

fun actionsArray(name: String, desc: String) = Prop(name, buildJsonObject {
    put("type", "array"); put("description", desc)
    put("items", buildJsonObject {
        put("type", "object")
        put("properties", buildJsonObject {
            put("tool", buildJsonObject { put("type", "string"); put("description", "Action tool name, e.g. tap, swipe, type_text.") })
            put("args", buildJsonObject { put("type", "object"); put("description", "Arguments of that tool, exactly as for a direct call.") })
        })
        putJsonArray("required") { add(JsonPrimitive("tool")) }
    })
})
