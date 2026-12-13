package io.github.ehb54.quiz

import android.content.ClipboardManager
import android.content.Context
import androidx.compose.ui.test.hasAnyAncestor
import androidx.compose.ui.test.hasContentDescription
import androidx.compose.ui.test.isDialog
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.performClick
import androidx.test.core.app.ActivityScenario
import androidx.test.core.app.ApplicationProvider
import io.github.ehb54.quiz.data.QuizStore
import io.github.ehb54.quiz.model.Quiz
import io.github.ehb54.quiz.model.QuizMode
import io.github.ehb54.quiz.model.QuizSettings
import org.junit.Test

/**
 * A text prompt can be copied while it is asked, and either side of a card gone
 * by from Look back: the text lands on the clipboard as it is.
 */
class CopyTextUiTest : QuizUiTest() {
    private fun saveWords() {
        val store = QuizStore(ApplicationProvider.getApplicationContext<Context>().filesDir)
        var quiz = Quiz("words", "Words", settings = QuizSettings(mode = QuizMode.Typed, shuffle = false))
        for ((german, english) in listOf("Post 120 annos patebo" to "the vault door", "zwei" to "two", "drei" to "three")) {
            quiz = quiz.addCard(german, english)
        }
        store.saveQuiz(quiz)
    }

    private fun waitForClipboard(scenario: ActivityScenario<MainActivity>, text: String) {
        compose.waitUntil(WAIT_MILLIS) {
            var clip: String? = null
            scenario.onActivity { activity ->
                clip = activity.getSystemService(ClipboardManager::class.java).primaryClip
                    ?.takeIf { it.itemCount > 0 }?.getItemAt(0)?.text?.toString()
            }
            clip == text
        }
    }

    @Test
    fun promptsAndSidesCanBeCopied() {
        saveWords()
        ActivityScenario.launch(MainActivity::class.java).use { scenario ->
            startQuiz("Words", 3)
            compose.waitForText("Post 120 annos patebo")
            compose.onNodeWithContentDescription("Copy the text").performClick()
            waitForClipboard(scenario, "Post 120 annos patebo")

            compose.answer("the vault door")
            compose.waitForText("zwei")
            compose.onNodeWithContentDescription("Look back").performClick()
            compose.waitForText("1 card back")
            // The card whole, its prompt side first: the second button copies the answer.
            compose.onAllNodes(hasContentDescription("Copy the text") and hasAnyAncestor(isDialog()))[1].performClick()
            waitForClipboard(scenario, "the vault door")
        }
    }
}
