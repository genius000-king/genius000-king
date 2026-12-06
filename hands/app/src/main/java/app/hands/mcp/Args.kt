package app.hands.mcp

import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive
import kotlinx.serialization.json.booleanOrNull
import kotlinx.serialization.json.doubleOrNull
import kotlinx.serialization.json.jsonArray
import kotlinx.serialization.json.jsonObject

/** Bad tool arguments: reported to the model as a tool error so it can correct itself. */
class ToolError(message: String) : Exception(message)

/** Lenient typed accessors over tool arguments (models sometimes send numbers as strings). */
class Args(val o: JsonObject) {
    private fun prim(k: String): JsonPrimitive? = o[k] as? JsonPrimitive

    fun str(k: String): String? = prim(k)?.takeIf { it.isString || it.content != "null" }?.content
    fun reqStr(k: String): String = str(k) ?: throw ToolError("Missing required argument '$k'")

    fun num(k: String): Double? = prim(k)?.let { it.doubleOrNull ?: it.content.trim().toDoubleOrNull() }
    fun reqNum(k: String): Double = num(k) ?: throw ToolError("Missing or non-numeric argument '$k'")
    fun long(k: String, def: Long): Long = num(k)?.toLong() ?: def
    fun int(k: String, def: Int): Int = num(k)?.toInt() ?: def

    fun bool(k: String, def: Boolean = false): Boolean =
        prim(k)?.let { it.booleanOrNull ?: when (it.content.lowercase()) { "true" -> true; "false" -> false; else -> null } } ?: def

    fun strList(k: String): List<String> = when (val v = o[k]) {
        is JsonArray -> v.map { (it as? JsonPrimitive)?.content ?: throw ToolError("'$k' must be an array of strings") }
        is JsonPrimitive -> listOf(v.content)
        else -> throw ToolError("Missing required argument '$k' (array of strings)")
    }

    fun objList(k: String): List<JsonObject> = when (val v = o[k]) {
        is JsonArray -> v.map { it as? JsonObject ?: throw ToolError("'$k' must be an array of objects") }
        else -> throw ToolError("Missing required argument '$k' (array of objects)")
    }

    @Suppress("unused") fun raw(k: String) = o[k]?.let { if (it is JsonObject) it.jsonObject else if (it is JsonArray) it.jsonArray else it }
}
