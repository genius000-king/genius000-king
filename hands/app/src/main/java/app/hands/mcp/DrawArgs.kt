package app.hands.mcp

import app.hands.device.DrawPlanner
import app.hands.device.Pt
import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonElement
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive
import kotlinx.serialization.json.doubleOrNull

/** Parses polylines from tool arguments: [[x,y],...] (or [{x,y},...]). Pure, JVM-testable. */
object DrawArgs {
    fun point(e: JsonElement, where: String): Pt = when (e) {
        is JsonArray -> {
            if (e.size < 2) throw ToolError("$where: a point must be [x,y]")
            Pt(num(e[0], where), num(e[1], where))
        }
        is JsonObject -> Pt(num(e["x"], where), num(e["y"], where))
        else -> throw ToolError("$where: a point must be [x,y]")
    }

    private fun num(e: JsonElement?, where: String): Double =
        (e as? JsonPrimitive)?.let { it.doubleOrNull ?: it.content.trim().toDoubleOrNull() } ?: throw ToolError("$where: coordinates must be numbers")

    fun stroke(e: JsonElement?, where: String): List<Pt> {
        val a = e as? JsonArray ?: throw ToolError("$where must be an array of [x,y] points")
        return a.mapIndexed { i, p -> point(p, "$where[$i]") }
    }

    fun strokes(e: JsonElement?): List<List<Pt>> {
        val a = e as? JsonArray ?: throw ToolError("Missing required argument 'strokes' (array of strokes, each an array of [x,y] points)")
        val res = a.mapIndexed { i, s -> stroke(s, "strokes[$i]") }
        check(res)
        return res
    }

    fun check(strokes: List<List<Pt>>) {
        try { DrawPlanner.validate(strokes) } catch (e: IllegalArgumentException) { throw ToolError(e.message ?: "invalid strokes") }
    }
}
