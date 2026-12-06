package app.hands.core.util

import java.security.MessageDigest
import java.security.SecureRandom
import java.util.Base64

object Token {
    /** 32 random bytes, base64url without padding (43 chars). */
    fun generate(random: SecureRandom = SecureRandom()): String {
        val b = ByteArray(32)
        random.nextBytes(b)
        return Base64.getUrlEncoder().withoutPadding().encodeToString(b)
    }

    /** Constant-time comparison (length-independent timing for equal-length secrets). */
    fun matches(expected: String, provided: String?): Boolean {
        if (provided == null || expected.isEmpty()) return false
        val a = MessageDigest.getInstance("SHA-256").digest(expected.toByteArray())
        val b = MessageDigest.getInstance("SHA-256").digest(provided.toByteArray())
        return MessageDigest.isEqual(a, b)
    }
}
