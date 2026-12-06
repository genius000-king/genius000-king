package app.hands.device

import java.text.Normalizer

/** Case-, diacritic- and tatweel-insensitive matching used by `open_app` (SPEC §2.8). */
object FuzzyMatch {
    data class Candidate(val label: String, val id: String)

    fun normalize(s: String): String {
        val d = Normalizer.normalize(s, Normalizer.Form.NFD)
        val sb = StringBuilder(d.length)
        for (ch in d) {
            val t = Character.getType(ch)
            if (t == Character.NON_SPACING_MARK.toInt()) continue // accents, Arabic harakat
            when (ch) {
                'ـ' -> continue // tatweel
                'أ', 'إ', 'آ' -> sb.append('ا')
                'ى' -> sb.append('ي')
                'ة' -> sb.append('ه')
                else -> sb.append(ch.lowercaseChar())
            }
        }
        return sb.toString().trim().replace(Regex("\\s+"), " ")
    }

    fun levenshtein(a: String, b: String): Int {
        if (a == b) return 0
        if (a.isEmpty()) return b.length
        if (b.isEmpty()) return a.length
        var prev = IntArray(b.length + 1) { it }
        var cur = IntArray(b.length + 1)
        for (i in 1..a.length) {
            cur[0] = i
            for (j in 1..b.length) {
                val cost = if (a[i - 1] == b[j - 1]) 0 else 1
                cur[j] = minOf(cur[j - 1] + 1, prev[j] + 1, prev[j - 1] + cost)
            }
            val t = prev; prev = cur; cur = t
        }
        return prev[b.length]
    }

    /**
     * Order of preference: exact package id, exact label, label prefix, label contains,
     * package contains, Levenshtein <= 2 on label (shortest distance wins).
     */
    fun best(query: String, candidates: List<Candidate>): Candidate? {
        val q = normalize(query)
        if (q.isEmpty()) return null
        candidates.firstOrNull { it.id.equals(query.trim(), ignoreCase = true) }?.let { return it }
        val labelled = candidates.map { it to normalize(it.label) }
        labelled.firstOrNull { it.second == q }?.let { return it.first }
        labelled.filter { it.second.startsWith(q) }.minByOrNull { it.second.length }?.let { return it.first }
        labelled.filter { it.second.contains(q) }.minByOrNull { it.second.length }?.let { return it.first }
        candidates.filter { it.id.lowercase().contains(q) }.minByOrNull { it.id.length }?.let { return it }
        var best: Pair<Candidate, Int>? = null
        for ((c, l) in labelled) {
            // compare against whole label and each word
            val d = (l.split(' ') + l).filter { it.isNotEmpty() }.minOf { levenshtein(q, it) }
            if (d <= 2 && (best == null || d < best.second)) best = c to d
        }
        return best?.first
    }
}
