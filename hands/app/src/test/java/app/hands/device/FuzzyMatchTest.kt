package app.hands.device

import app.hands.device.FuzzyMatch.Candidate
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class FuzzyMatchTest {
    private val apps = listOf(
        Candidate("Chrome", "com.android.chrome"),
        Candidate("YouTube", "com.google.android.youtube"),
        Candidate("YouTube Music", "com.google.android.apps.youtube.music"),
        Candidate("Settings", "com.android.settings"),
        Candidate("الكاميرا", "com.android.camera"),
        Candidate("Café Maps", "com.cafe.maps"),
        Candidate("WhatsApp", "com.whatsapp"),
    )

    @Test fun exactPackageWins() = assertEquals("com.whatsapp", FuzzyMatch.best("com.whatsapp", apps)?.id)
    @Test fun caseInsensitiveLabel() = assertEquals("com.android.chrome", FuzzyMatch.best("cHROME", apps)?.id)
    @Test fun exactLabelBeatsPrefix() = assertEquals("com.google.android.youtube", FuzzyMatch.best("youtube", apps)?.id)
    @Test fun diacriticInsensitive() = assertEquals("com.cafe.maps", FuzzyMatch.best("cafe", apps)?.id)
    @Test fun containsMatch() = assertEquals("com.google.android.apps.youtube.music", FuzzyMatch.best("tube music", apps)?.id)
    @Test fun levenshteinTypo() = assertEquals("com.whatsapp", FuzzyMatch.best("whatsap", apps)?.id)
    @Test fun twoEditTypo() = assertEquals("com.android.settings", FuzzyMatch.best("setings", apps)?.id)
    @Test fun arabicLabel() = assertEquals("com.android.camera", FuzzyMatch.best("الكاميرا", apps)?.id)
    @Test fun arabicVariantsNormalised() {
        assertEquals(FuzzyMatch.normalize("أحمد"), FuzzyMatch.normalize("احمد"))
        assertEquals(FuzzyMatch.normalize("كَتَبَ"), FuzzyMatch.normalize("كتب"))
    }
    @Test fun noMatch() = assertNull(FuzzyMatch.best("zzzzzzzz", apps))
    @Test fun blankQuery() = assertNull(FuzzyMatch.best("  ", apps))
    @Test fun levenshteinBasics() {
        assertEquals(3, FuzzyMatch.levenshtein("kitten", "sitting"))
        assertEquals(0, FuzzyMatch.levenshtein("a", "a"))
    }
}
