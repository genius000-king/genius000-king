package app.hands.mcp

import app.hands.device.DeviceApi
import app.hands.device.ShotOptions
import app.hands.device.TouchFeed
import io.ktor.utils.io.ByteWriteChannel
import io.ktor.utils.io.writeFully
import io.ktor.utils.io.writeStringUtf8
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.isActive
import kotlinx.coroutines.withTimeoutOrNull
import java.util.concurrent.atomic.AtomicInteger

/** MJPEG viewer for a human (SPEC §6): ~1 fps, shares the screenshot rate limiter via DeviceApi. */
class LiveStream(private val device: DeviceApi, private val feed: TouchFeed) {
    private val active = AtomicInteger(0)

    fun tryAcquire(): Boolean = active.incrementAndGet() <= MAX_STREAMS || run { active.decrementAndGet(); false }

    suspend fun pump(out: ByteWriteChannel) {
        try {
            while (currentCoroutineContext().isActive) {
                try {
                    val s = device.screenshot(ShotOptions(format = "jpeg"))
                    out.writeStringUtf8("--frame\r\nContent-Type: ${s.mimeType}\r\nContent-Length: ${s.bytes.size}\r\n\r\n")
                    out.writeFully(s.bytes)
                    out.writeStringUtf8("\r\n")
                    out.flush()
                } catch (e: app.hands.device.DeviceException) {
                    delay(2000) // accessibility off or rate limited: keep the connection and retry
                }
                delay(250)
            }
        } finally {
            active.decrementAndGet()
        }
    }

    /** Long-poll: returns events after [since] as JSON, waiting up to 20 s for new ones. */
    suspend fun events(since: Long): String {
        if (feed.latest.value <= since) withTimeoutOrNull(20_000) { feed.latest.first { it > since } }
        val evs = feed.since(since)
        val last = evs.lastOrNull()?.seq ?: since
        return buildString {
            append("{\"last\":").append(last).append(",\"events\":[")
            evs.forEachIndexed { i, e ->
                if (i > 0) append(',')
                append("{\"k\":\"").append(e.kind).append("\",\"x1\":").append(e.x1).append(",\"y1\":").append(e.y1)
                append(",\"x2\":").append(e.x2).append(",\"y2\":").append(e.y2).append(",\"d\":").append(e.durMs).append('}')
            }
            append("]}")
        }
    }

    companion object {
        const val MAX_STREAMS = 2

        fun page(token: String): String = """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Hands · Live</title><style>
html,body{margin:0;background:#0D0D0E;color:#F2F1EE;font:14px system-ui,sans-serif;height:100%}
body{display:flex;flex-direction:column;align-items:center;justify-content:center;background:radial-gradient(circle at 50% 30%,#1C1C1E,#0D0D0E 70%)}
.wrap{position:relative;max-height:92vh;border:1px solid rgba(255,255,255,.14);border-radius:28px;overflow:hidden;background:#161617}
img{display:block;max-height:92vh;max-width:96vw}canvas{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
p{color:#8E8E93;margin:10px}</style></head><body>
<div class="wrap"><img id="i" src="/live/$token/stream"><canvas id="c"></canvas></div><p>Hands · live view (about 1 frame per second)</p>
<script>
const img=document.getElementById('i'),cv=document.getElementById('c'),ctx=cv.getContext('2d');let fx=[],last=0;
function size(){cv.width=img.clientWidth;cv.height=img.clientHeight}img.onload=size;addEventListener('resize',size);
function add(e){const s=cv.width/(img.naturalWidth||cv.width);fx.push({k:e.k,x:e.x1*s,y:e.y1*s,x2:e.x2*s,y2:e.y2*s,t:performance.now(),d:Math.max(e.d,300)})}
function draw(){ctx.clearRect(0,0,cv.width,cv.height);const n=performance.now();fx=fx.filter(f=>n-f.t<f.d+600);
for(const f of fx){const a=n-f.t,p=Math.min(1,a/550);ctx.strokeStyle='rgba(239,237,231,'+(0.9*(1-p))+')';ctx.lineWidth=2.5;
ctx.beginPath();ctx.arc(f.x,f.y,18+46*p,0,6.3);ctx.stroke();ctx.fillStyle='rgba(239,237,231,'+Math.max(0,1-a/500)+')';ctx.beginPath();ctx.arc(f.x,f.y,9,0,6.3);ctx.fill();
if(f.x!==f.x2||f.y!==f.y2){const q=Math.min(1,a/f.d);ctx.strokeStyle='rgba(239,237,231,.7)';ctx.lineWidth=6;ctx.beginPath();ctx.moveTo(f.x,f.y);ctx.lineTo(f.x+(f.x2-f.x)*q,f.y+(f.y2-f.y)*q);ctx.stroke()}}
requestAnimationFrame(draw)}draw();
async function poll(){try{const r=await fetch('/live/$token/events?since='+last);const j=await r.json();last=j.last;j.events.forEach(add)}catch(e){await new Promise(r=>setTimeout(r,1500))}poll()}poll();
</script></body></html>"""
    }
}
