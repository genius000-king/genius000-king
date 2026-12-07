package app.hands.device

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Assert.fail
import org.junit.Test

class DrawPlannerTest {
    private fun stroke(n: Int, x0: Double = 0.0) = List(n) { Pt(x0 + it, it.toDouble()) }

    @Test fun capsAreEnforced() {
        try { DrawPlanner.plan(List(201) { stroke(2) }, 120, 60_000, 10); fail() } catch (e: IllegalArgumentException) { assertTrue(e.message!!.contains("200")) }
        try { DrawPlanner.plan(listOf(stroke(1500), stroke(501)), 120, 60_000, 10); fail() } catch (e: IllegalArgumentException) { assertTrue(e.message!!.contains("2000")) }
        try { DrawPlanner.plan(emptyList(), 120, 60_000, 10); fail() } catch (e: IllegalArgumentException) { }
        try { DrawPlanner.plan(listOf(emptyList()), 120, 60_000, 10); fail() } catch (e: IllegalArgumentException) { }
    }

    @Test fun packsStrokesSequentiallyIntoGestures() {
        val g = DrawPlanner.plan(List(25) { stroke(3) }, 100, 60_000, 10)
        assertEquals(listOf(10, 10, 5), g.map { it.strokes.size })
        val first = g[0].strokes
        assertEquals(0L, first[0].startMs)
        assertEquals(100L, first[0].durationMs)
        assertEquals(100L + DrawPlanner.GAP_MS, first[1].startMs)
        // total duration of a gesture covers its last stroke
        assertEquals(first.last().startMs + first.last().durationMs, g[0].totalMs)
        assertEquals(0L, g[1].strokes[0].startMs)
    }

    @Test fun maxGestureDurationStartsANewGesture() {
        val g = DrawPlanner.plan(List(6) { stroke(3) }, 1000, 2500, 10)
        // 1000+gap+1000 fits, a third would exceed 2500
        assertEquals(listOf(2, 2, 2), g.map { it.strokes.size })
        assertTrue(g.all { it.totalMs <= 2500 })
    }

    @Test fun longStrokeIsSplitIntoChunksSharingEndpoints() {
        val g = DrawPlanner.plan(listOf(stroke(11)), 5000, 2000, 10)
        val chunks = g.flatMap { it.strokes }
        assertTrue(chunks.size >= 3)
        assertTrue(chunks.all { it.durationMs <= 2000 })
        assertEquals(5000L, chunks.sumOf { it.durationMs })
        assertEquals(chunks[0].points.last(), chunks[1].points.first())
        assertEquals(Pt(0.0, 0.0), chunks.first().points.first())
        assertEquals(Pt(10.0, 10.0), chunks.last().points.last())
    }

    @Test fun singlePointIsADot() {
        val g = DrawPlanner.plan(listOf(listOf(Pt(5.0, 5.0))), 120, 60_000, 10)
        assertEquals(1, g.single().strokes.single().points.size)
    }

    @Test fun durationIsClampedPerStroke() {
        assertEquals(10L, DrawPlanner.plan(listOf(stroke(2)), 1, 60_000, 10).single().strokes.single().durationMs)
    }
}
