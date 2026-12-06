package app.hands.core.log

import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import java.util.concurrent.atomic.AtomicLong

class LogEvent(
    val id: Long,
    val atMs: Long,
    val tool: String,
    val summary: String,
    val durationMs: Long,
    val ok: Boolean,
    val error: String?,
    val thumbnail: ByteArray?,
)

/** In-memory ring buffer (500) of tool calls, newest first, observable by the UI. */
class EventLog(private val clock: () -> Long = System::currentTimeMillis, private val capacity: Int = 500) {
    private val ids = AtomicLong(0)
    private val _events = MutableStateFlow<List<LogEvent>>(emptyList())
    val events: StateFlow<List<LogEvent>> = _events.asStateFlow()
    private val _count = MutableStateFlow(0)
    val actionCount: StateFlow<Int> = _count.asStateFlow()
    private val requestTimes = ArrayDeque<Long>()

    @Synchronized
    fun add(tool: String, summary: String, durationMs: Long, ok: Boolean, error: String? = null, thumbnail: ByteArray? = null): LogEvent {
        val e = LogEvent(ids.incrementAndGet(), clock(), tool, summary, durationMs, ok, error, thumbnail)
        var next = ArrayList<LogEvent>(minOf(capacity, _events.value.size + 1))
        next.add(e)
        next.addAll(_events.value)
        if (next.size > capacity) next = ArrayList(next.subList(0, capacity))
        // keep only the 20 most recent thumbnails
        var seen = 0
        for (i in next.indices) {
            val ev = next[i]
            if (ev.thumbnail != null && ++seen > MAX_THUMBS) {
                next[i] = LogEvent(ev.id, ev.atMs, ev.tool, ev.summary, ev.durationMs, ev.ok, ev.error, null)
            }
        }
        _events.value = next
        _count.value = _count.value + 1
        return e
    }

    /** Count every HTTP/JSON-RPC request so the UI can show "connected clients". */
    @Synchronized
    fun noteRequest() { requestTimes.addLast(clock()); prune() }

    @Synchronized
    fun requestsInLast(ms: Long): Int { prune(); val cut = clock() - ms; return requestTimes.count { it >= cut } }

    private fun prune() { val cut = clock() - 120_000; while (requestTimes.isNotEmpty() && requestTimes.first() < cut) requestTimes.removeFirst() }

    @Synchronized
    fun clear() { _events.value = emptyList() }

    companion object { const val MAX_THUMBS = 20 }
}
