package io.github.ehb54.quiz

import android.content.Context
import androidx.compose.ui.test.onAllNodesWithContentDescription
import androidx.compose.ui.test.onAllNodesWithText
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.test.core.app.ActivityScenario
import androidx.test.core.app.ApplicationProvider
import io.github.ehb54.quiz.data.QuizStore
import io.github.ehb54.quiz.model.Quiz
import io.github.ehb54.quiz.model.QuizMode
import io.github.ehb54.quiz.model.QuizSettings
import org.junit.Test

/**
 * A heart on a quiz's page puts it among the favorites; a session shows its
 * progress under the top bar; and a quiz played is listed as recently played.
 */
class FavoritesRecentUiTest : QuizUiTest() {
    private fun save(name: String, vararg words: Pair<String, String>) {
        val store = QuizStore(ApplicationProvider.getApplicationContext<Context>().filesDir)
        val quiz = words.fold(Quiz(name, name, settings = QuizSettings(mode = QuizMode.Typed, shuffle = false))) { q, (a, b) ->
            q.addCard(a, b)
        }
        store.saveQuiz(quiz)
    }

    /** Turns the quiz list's filter [label] on or off, opening the filters if they are closed. */
    private fun toggleFilter(label: String) {
        if (compose.onAllNodesWithText(label).fetchSemanticsNodes().isEmpty()) {
            compose.onNodeWithText("Filters").performClick()
        }
        compose.onNodeWithText(label).performClick()
        compose.waitForIdle()
    }

    @Test
    fun heartsProgressAndRecentlyPlayed() {
        save("Words", "eins" to "one", "zwei" to "two", "drei" to "three")
        save("Other", "rot" to "red")
        ActivityScenario.launch(MainActivity::class.java).use {
            compose.waitForText("Words")
            // Nothing hearted or played yet.
            toggleFilter("Favorites")
            compose.waitForText("Nothing matches.")
            toggleFilter("Favorites")
            toggleFilter("Recently played")
            compose.waitForText("Nothing matches.")
            toggleFilter("Recently played")
            compose.waitForText("Other")

            // A heart on the quiz's page; the list shows it too.
            compose.onNodeWithText("Words").performClick()
            compose.waitForText("Start (3 cards due)")
            compose.onNodeWithContentDescription("Add to favorites").performClick()
            compose.waitUntil(WAIT_MILLIS) {
                compose.onAllNodesWithContentDescription("Remove from favorites").fetchSemanticsNodes().isNotEmpty()
            }
            pressBack()
            compose.waitForText("Other")
            compose.onNodeWithContentDescription("Favorite").assertExists()
            toggleFilter("Favorites")
            compose.waitForText("1 quiz")
            compose.onNodeWithText("Words").assertExists()
            compose.onNodeWithText("Other").assertDoesNotExist()
            compose.onNodeWithContentDescription("Clear search").performClick()
            compose.waitForText("Other")

            // A session's progress, card by card.
            startQuiz("Words", 3)
            compose.waitForText("0%")
            compose.answer("one")
            compose.waitForText("33%")
            compose.answer("two")
            compose.waitForText("66%")
            compose.answer("three")
            compose.waitForText("Done")
            compose.onNodeWithContentDescription("Back").performClick()
            compose.waitForText("Shuffle")
            pressBack()
            compose.waitForText("Other")

            // Played now: listed, with when.
            toggleFilter("Recently played")
            compose.waitForText("Played today")
            compose.onNodeWithText("1 quiz").assertExists()
            compose.onNodeWithText("Other").assertDoesNotExist()
        }
    }
}
