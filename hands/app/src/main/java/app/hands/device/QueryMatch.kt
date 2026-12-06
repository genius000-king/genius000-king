package app.hands.device

/** Matching for find_elements. Password fields never match on content so their value cannot be probed. */
object QueryMatch {
    fun matches(q: String, text: String?, desc: String?, id: String?, isPassword: Boolean): Boolean {
        if (isPassword) return id?.lowercase()?.contains(q) == true
        return text?.lowercase()?.contains(q) == true || desc?.lowercase()?.contains(q) == true || id?.lowercase()?.contains(q) == true
    }
}
