package io.github.ehb54.quiz

import androidx.compose.ui.test.junit4.v2.createComposeRule
import androidx.compose.ui.test.onAllNodesWithText
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import io.github.ehb54.core.desktop.AppTheme
import io.github.ehb54.core.desktop.Application
import io.github.ehb54.core.desktop.BuildInfo
import io.github.ehb54.core.desktop.viewModel
import io.github.ehb54.quiz.data.saveLanguage
import io.github.ehb54.quiz.data.savedLanguage
import io.github.ehb54.quiz.ui.InAppLanguage
import io.github.ehb54.quiz.ui.QuizApp
import io.github.ehb54.quiz.ui.QuizViewModel
import io.github.ehb54.quiz.ui.applySavedLanguage
import org.junit.Assert.assertEquals
import org.junit.Rule
import org.junit.Test
import org.junit.rules.TemporaryFolder
import java.util.Locale

/**
 * The app's language on the desktop, set up as Main.kt does: read at the start,
 * changed in the ⋮ menu and shown at once. German with Sie comes from
 * values-b+de+formal, and each language has the desktop's own wording ("Click").
 */
class LanguageDesktopTest {
    @get:Rule
    val compose = createComposeRule()

    @get:Rule
    val folder = TemporaryFolder()

    private fun waitForText(text: String) = compose.waitUntil(15_000) {
        compose.onAllNodesWithText(text, substring = true).fetchSemanticsNodes().isNotEmpty()
    }

    private fun pick(menu: String, entry: String, language: String) {
        compose.onNodeWithContentDescription(menu).performClick()
        compose.onNodeWithText(entry).performClick()
        compose.onNodeWithText(language).performClick()
        compose.waitForIdle()
    }

    @Test
    fun theLanguageChangesAtOnceAndIsKept() {
        val system = Locale.getDefault()
        try {
            val app = Application("Quiz", folder.root)
            // Chosen on an earlier run: German with Sie.
            saveLanguage(app.filesDir, "de-formal")
            applySavedLanguage(app.filesDir)
            compose.setContent {
                val vm = viewModel<QuizViewModel>()
                AppTheme {
                    InAppLanguage {
                        QuizApp(BuildInfo("test", 1, "now"), vm)
                    }
                }
            }
            waitForText("Klicken Sie auf +")

            pick("Weitere Optionen", "Sprache (Language)…", "Español")
            waitForText("Haz clic en +")
            assertEquals("es", savedLanguage(app.filesDir))

            pick("Más opciones", "Idioma (Language)…", "Idioma del sistema")
            waitForText("Click + to make one")
            assertEquals("", savedLanguage(app.filesDir))
        } finally {
            Locale.setDefault(system)
        }
    }
}
