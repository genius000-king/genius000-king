package app.hands.device

import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow

/** Recent touches in screenshot image space, so the browser "live view" can draw them (SPEC §6). */
class TouchFeed(private val cap: Int = 64, private val clock: () -> Long = System::currentTimeMillis) {
    data class Ev(val seq: Long, val t: Long, val kind: String, val x1: Int, val y1: Int, val x2: Int, val y2: Int, val durMs: Long)

    private val buf = ArrayDeque<Ev>()
    private val _latest = MutableStateFlow(0L)
    val latest: StateFlow<Long> = _latest.asStateFlow()

    @Synchronized
    fun emit(kind: String, x1: Int, y1: Int, x2: Int = x1, y2: Int = y1, durMs: Long = 0) {
        val ev = Ev(_latest.value + 1, clock(), kind, x1, y1, x2, y2, durMs)
        buf.addLast(ev)
        while (buf.size > cap) buf.removeFirst()
        _latest.value = ev.seq
    }

    @Synchronized
    fun since(seq: Long): List<Ev> = buf.filter { it.seq > seq }
}
