package io.github.ehb54.quiz

import android.content.Context
import androidx.compose.ui.test.hasAnyAncestor
import androidx.compose.ui.test.hasContentDescription
import androidx.compose.ui.test.hasText
import androidx.compose.ui.test.isDialog
import androidx.compose.ui.test.onAllNodesWithContentDescription
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.test.core.app.ActivityScenario
import androidx.test.core.app.ApplicationProvider
import io.github.ehb54.quiz.data.QuizStore
import io.github.ehb54.quiz.model.Quiz
import org.junit.Test

/**
 * A heart on a group puts it among the favorites, above the quizzes hearted, and
 * Back from there comes back to them. The heart outlasts the app, and goes with the group.
 */
class FavoriteGroupsUiTest : QuizUiTest() {
    private fun save(name: String, vararg group: String, favorite: Boolean = false) {
        val store = QuizStore(ApplicationProvider.getApplicationContext<Context>().filesDir)
        store.saveQuiz(Quiz(name, name, group = group.toList(), favorite = favorite).addCard("a", "b"))
    }

    private fun waitForDescription(description: String) = compose.waitUntil(WAIT_MILLIS) {
        compose.onAllNodesWithContentDescription(description).fetchSemanticsNodes().isNotEmpty()
    }

    private fun showFavorites() {
        compose.onNodeWithText("Filters").performClick()
        compose.onNodeWithText("Favorites").performClick()
        compose.waitForIdle()
    }

    @Test
    fun aGroupCanBeAFavorite() {
        save("Lecture 1", "GA", "GA 147")
        save("Lecture 2", "GA", "GA 147")
        save("Lecture 3", "GA", "GA 013")
        save("My words", favorite = true)
        ActivityScenario.launch(MainActivity::class.java).use {
            compose.waitForText("My words")
            // The top is no group: no heart there.
            compose.onNodeWithContentDescription("Add to favorites").assertDoesNotExist()
            openGroup("GA")
            openGroup("GA 147")
            compose.onNodeWithContentDescription("Add to favorites").performClick()
            waitForDescription("Remove from favorites")
            pressBack()
            compose.waitForText("Search in GA")
            compose.onNode(hasText("GA 147") and hasContentDescription("Favorite")).assertExists()
            compose.onNode(hasText("GA 013") and hasContentDescription("Favorite")).assertDoesNotExist()
        }
        // Opened again, from the disk.
        ActivityScenario.launch(MainActivity::class.java).use {
            compose.waitForText("My words")
            showFavorites()
            compose.waitForText("1 group · 1 quiz")
            compose.onNode(hasText("GA 147") and hasText("GA") and hasText("2 quizzes")).assertExists()
            compose.onNodeWithText("My words").assertExists()
            compose.onNodeWithText("Lecture 1").assertDoesNotExist()

            // Into the group and a quiz, and all the way back to the favorites.
            openGroup("GA 147")
            compose.onNodeWithText("Lecture 1").performClick()
            compose.waitForText("Start (1 card due)")
            pressBack()
            compose.waitForText("Search in GA 147")
            pressBack()
            compose.waitForText("1 group · 1 quiz")

            // Deleted, the group is no favorite any more.
            openGroup("GA 147")
            compose.onNodeWithContentDescription("More options").performClick()
            compose.onNodeWithText("Delete group").performClick()
            compose.waitForText("Delete the group GA 147 and its 2 quizzes", substring = true)
            compose.onNode(hasText("Delete group") and hasAnyAncestor(isDialog())).performClick()
            compose.waitForText("Search in GA")
            compose.onNodeWithText("Lecture 1").assertDoesNotExist()
            pressBack()
            compose.waitForText("1 quiz")
            compose.onNodeWithText("My words").assertExists()
            compose.onNodeWithText("GA 147").assertDoesNotExist()
        }
    }
}
