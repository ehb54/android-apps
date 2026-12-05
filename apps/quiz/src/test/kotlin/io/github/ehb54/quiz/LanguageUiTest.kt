package io.github.ehb54.quiz

import android.content.Context
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.test.core.app.ActivityScenario
import androidx.test.core.app.ApplicationProvider
import io.github.ehb54.quiz.data.saveLanguage
import io.github.ehb54.quiz.data.savedLanguage
import org.junit.Assert.assertEquals
import org.junit.Test

/**
 * The app's language, chosen in the ⋮ menu: kept for the next start, shown at
 * once (the activity starts over in it), and German both with du and with Sie,
 * Sie from values-b+de+formal over values-de.
 */
class LanguageUiTest : QuizUiTest() {
    private val files get() = ApplicationProvider.getApplicationContext<Context>().filesDir

    private fun pick(menu: String, entry: String, language: String) {
        compose.onNodeWithContentDescription(menu).performClick()
        compose.onNodeWithText(entry).performClick()
        compose.onNodeWithText(language).performClick()
    }

    @Test
    fun theLanguageIsChosenInTheApp() {
        // Chosen on an earlier run: German with Sie.
        saveLanguage(files, "de-formal")
        ActivityScenario.launch(MainActivity::class.java).use {
            compose.waitForText("Tippen Sie auf +", substring = true)
            // Text that is the same with du and Sie comes from values-de.
            compose.onNodeWithContentDescription("Neues Quiz").assertExists()

            pick("Weitere Optionen", "Sprache (Language)…", "Deutsch (du)")
            compose.waitForText("Tippe auf +", substring = true)
            assertEquals("de", savedLanguage(files))

            pick("Weitere Optionen", "Sprache (Language)…", "Français")
            compose.waitForText("Touchez + pour en créer un", substring = true)

            // Back to the system's language: English on Robolectric.
            pick("Plus d’options", "Langue (Language)…", "Langue du système")
            compose.waitForText("Tap + to make one", substring = true)
            assertEquals("", savedLanguage(files))
        }
    }
}
