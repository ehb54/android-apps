package io.github.ehb54.quiz

import androidx.compose.ui.test.hasText
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.test.core.app.ActivityScenario
import io.github.ehb54.quiz.engine.level
import io.github.ehb54.quiz.engine.parseCatalog
import io.github.ehb54.quiz.engine.path
import org.junit.Test
import java.io.File

/**
 * The sample library's groups: they open like folders, say how many of their
 * quizzes are added, and can be added whole; searching and filters list the
 * samples flat, from all groups.
 */
class SampleGroupsUiTest : QuizUiTest() {
    private val catalog = parseCatalog(File("samples/catalog.json").readText())

    private fun exists(name: String, text: String) {
        compose.waitForText(text)
        compose.onNode(hasText(name) and hasText(text)).assertExists()
    }

    @Test
    fun samplesAreInGroupsAndCanBeFoundFlat() {
        // Counts come from the catalog, so the test holds when samples are added.
        val ga = level(catalog.files, emptyList()) { it.path }.folders.single { it.name == "GA" }
        val quizzes = ga.items.sumOf { it.quizzes.size }
        val withSounds = catalog.files.flatMap { it.quizzes }.filter { it.sounds > 0 }
        ActivityScenario.launch(MainActivity::class.java).use {
            compose.waitForText("No quizzes yet", substring = true)
            openSamples()
            exists("GA", "${ga.groups} groups · $quizzes quizzes")
            exists("Chemistry", "2 quizzes")
            compose.onNodeWithText("Amino acids").assertDoesNotExist()

            // A group says how many of its quizzes are added, and adds the rest.
            openGroup("Chemistry")
            addSample("Amino acids")
            pressBack()
            exists("Chemistry", "2 quizzes · 1 added")
            pressInList("Add all of Chemistry")
            waitForMessage("Added Chemical symbols.")
            exists("Chemistry", "2 quizzes · 2 added")
            compose.onNodeWithContentDescription("Add all of Chemistry").assertDoesNotExist()

            // Flat, everything with sounds, from all groups, each with the group it is in.
            compose.onNodeWithText("Filters").performClick()
            compose.onNodeWithText("Sounds").performClick()
            compose.waitForText("${withSounds.size} quizzes")
            scrollListTo("Core dictation")
            compose.onNode(hasText("Core dictation") and hasText("German › Core")).assertExists()
            compose.onNodeWithText("Sounds").performClick()

            // Search and filters together; a sample can be added from there. One word is
            // the group's and one the quiz's, so quizzes on chemistry elsewhere don't count.
            search("amino chem")
            compose.waitForText("1 quiz")
            compose.onNodeWithText("Not added").performClick()
            compose.waitForText("Nothing matches.")
            compose.onNodeWithContentDescription("Clear search").performClick()
            search("starter colors")
            compose.waitForText("1 quiz")
            addSample("Colors")

            // Back leaves the flat view, then the library; the quiz list has the same groups.
            pressBack(2)
            compose.waitForText("Chemistry")
            compose.onNode(hasText("Chemistry") and hasText("2 quizzes")).assertExists()
            compose.onNode(hasText("German") and hasText("1 group · 1 quiz")).assertExists()
        }
    }
}
