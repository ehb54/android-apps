package io.github.ehb54.quiz

import android.content.Context
import androidx.compose.ui.test.hasAnyAncestor
import androidx.compose.ui.test.hasScrollToIndexAction
import androidx.compose.ui.test.hasText
import androidx.compose.ui.test.isDialog
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollToNode
import androidx.test.core.app.ActivityScenario
import androidx.test.core.app.ApplicationProvider
import io.github.ehb54.quiz.data.QuizStore
import io.github.ehb54.quiz.model.Quiz
import org.junit.Test

/**
 * In the sample library, a file with several quizzes adds all of those not
 * added yet at once, and updates all the outdated ones, each with a button
 * beside its name that goes when nothing is left for it to do.
 */
class SampleFileUiTest : QuizUiTest() {
    /** Before the app starts, saves the quiz of [tab] as added from an older version of [file]. */
    private fun saveOutdated(file: String, tab: String) {
        val store = QuizStore(ApplicationProvider.getApplicationContext<Context>().filesDir)
        store.saveQuiz(Quiz("old-$tab", tab, source = "$file#$tab", sourceVersion = "old").addCard("alt", "old"))
    }

    /** Scrolls to the sample file [file]'s name and checks which of its buttons are there. */
    private fun assertButtons(file: String, addAll: Boolean, updateAll: Boolean) {
        compose.onNode(hasScrollToIndexAction()).performScrollToNode(hasText(file, substring = true))
        val name = file.substringBeforeLast('.')
        for ((label, there) in listOf("Add all of $name" to addAll, "Update all of $name" to updateAll)) {
            val button = compose.onNodeWithContentDescription(label)
            if (there) button.assertExists() else button.assertDoesNotExist()
        }
    }

    /** Scrolls to the row of the sample quiz [name], which must show [note], and checks its button [button] is there. */
    private fun assertRow(name: String, note: String, button: String) {
        compose.onNode(hasScrollToIndexAction()).performScrollToNode(hasText(name) and hasText(note, substring = true))
        compose.onNodeWithContentDescription("$button $name").assertExists()
    }

    @Test
    fun aFilesQuizzesAreAddedAndUpdatedTogether() {
        // History nouns.xlsx has the tabs nouns, articles and plurals; German starter.xlsx has Numbers and Colors.
        saveOutdated("History nouns.xlsx", "History nouns")
        saveOutdated("German starter.xlsx", "Numbers")
        saveOutdated("German starter.xlsx", "Colors")
        ActivityScenario.launch(MainActivity::class.java).use {
            compose.waitForText("German")
            openSamples()
            openGroup("German")
            openGroup("Starter")

            // Nothing to add: only Update all, which updates both.
            assertButtons("German starter.xlsx", addAll = false, updateAll = true)
            pressInList("Update all of German starter")
            waitForMessage("Updated 2 sample quizzes.")
            assertRow("Numbers", "10 cards · added", "Remove")
            assertRow("Colors", "8 cards · added", "Remove")
            assertButtons("German starter.xlsx", addAll = false, updateAll = false)

            pressBack()
            openGroup("History")
            // Add all adds the other two, and leaves the outdated one for Update all.
            assertButtons("History nouns.xlsx", addAll = true, updateAll = true)
            pressInList("Add all of History nouns")
            waitForMessage("Added 2 sample quizzes.")
            assertButtons("History nouns.xlsx", addAll = false, updateAll = true)
            assertRow("History nouns", "update available", "Update")
            assertRow("History articles", "added", "Remove")
            assertRow("History plurals", "added", "Remove")
            pressInList("Update all of History nouns")
            waitForMessage("Updated History nouns. Progress on unchanged cards is kept.")
            assertButtons("History nouns.xlsx", addAll = false, updateAll = false)

            // Removing one offers Add all again; a file that is one quiz has just the quiz's own Add.
            pressInList("Remove History plurals")
            compose.onNode(hasText("Remove") and hasAnyAncestor(isDialog())).performClick()
            waitForMessage("Removed History plurals.")
            assertButtons("History nouns.xlsx", addAll = true, updateAll = false)
            assertButtons("History pictures.zip", addAll = false, updateAll = false)
            assertRow("History pictures", "cards", "Add")

            pressBack(3)
            openGroup("German")
            openGroup("History")
            compose.waitForText("History articles")
        }
    }
}
