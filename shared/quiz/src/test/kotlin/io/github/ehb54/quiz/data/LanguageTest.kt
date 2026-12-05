package io.github.ehb54.quiz.data

import org.junit.Assert.assertEquals
import org.junit.Rule
import org.junit.Test
import org.junit.rules.TemporaryFolder

class LanguageTest {
    @get:Rule
    val folder = TemporaryFolder()

    @Test
    fun theChosenLanguageIsKeptUntilTheSystemsIsChosenAgain() {
        val root = folder.newFolder()
        assertEquals("", savedLanguage(root))
        saveLanguage(root, "de-formal")
        assertEquals("de-formal", savedLanguage(root))
        saveLanguage(root, "fr")
        assertEquals("fr", savedLanguage(root))
        saveLanguage(root, "")
        assertEquals("", savedLanguage(root))
    }
}
