package io.github.ehb54.quiz

import android.content.Context
import androidx.compose.ui.test.hasAnyAncestor
import androidx.compose.ui.test.hasText
import androidx.compose.ui.test.isDialog
import androidx.compose.ui.test.onAllNodesWithText
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.test.core.app.ActivityScenario
import androidx.test.core.app.ApplicationProvider
import io.github.ehb54.quiz.data.QuizStore
import io.github.ehb54.quiz.model.Quiz
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/**
 * An open group's menu deletes it, at any depth, with every quiz in it and in
 * the groups within it, after asking; pictures another quiz still uses stay.
 */
class GroupDeleteUiTest : QuizUiTest() {
    private val store by lazy { QuizStore(ApplicationProvider.getApplicationContext<Context>().filesDir) }

    private fun save(name: String, picture: String, vararg group: String) {
        store.mediaDir.mkdirs()
        File(store.mediaDir, picture).writeBytes(byteArrayOf(1))
        store.saveQuiz(Quiz(name, name, group = group.toList()).addCard("a", "b", mediaA = picture))
    }

    private fun deleteGroup(confirmation: String) {
        compose.onNodeWithContentDescription("More options").performClick()
        compose.onNodeWithText("Delete group").performClick()
        compose.waitForText(confirmation, substring = true)
        compose.onNode(hasText("Delete group") and hasAnyAncestor(isDialog())).performClick()
        compose.waitForIdle()
    }

    @Test
    fun aGroupIsDeletedWithAllItHolds() {
        save("GA 148 01", "shared.png", "GA", "GA 148")
        save("GA 148 02", "own.png", "GA", "GA 148")
        save("GA 136 01", "other.png", "GA", "GA 136")
        save("My words", "shared.png")
        val own = File(store.mediaDir, "own.png")
        val shared = File(store.mediaDir, "shared.png")
        ActivityScenario.launch(MainActivity::class.java).use {
            compose.waitForText("My words")
            // The top is no group: nothing to delete there.
            compose.onNodeWithContentDescription("More options").performClick()
            compose.waitForText("Sample quizzes…")
            compose.onNodeWithText("Delete group").assertDoesNotExist()
            compose.onNodeWithText("About").performClick()
            compose.waitForText("Version ", substring = true)
            compose.onNode(hasText("OK") and hasAnyAncestor(isDialog())).performClick()
            compose.waitUntil(WAIT_MILLIS) {
                compose.onAllNodesWithText("Version ", substring = true).fetchSemanticsNodes().isEmpty()
            }

            // A group within a group: the list goes back to the one around it.
            openGroup("GA")
            openGroup("GA 148")
            deleteGroup("Delete the group GA 148 and its 2 quizzes, with all their cards?")
            compose.waitForText("Search in GA")
            compose.onNodeWithText("GA 136").assertExists()
            compose.onNodeWithText("GA 148").assertDoesNotExist()
            compose.waitUntil(WAIT_MILLIS) { !own.exists() }
            assertTrue("My words still uses it", shared.exists())

            // A group of groups, from the top level down.
            deleteGroup("Delete the group GA and its 1 quiz, with all its cards?")
            compose.waitForText("My words")
            compose.onNodeWithText("GA").assertDoesNotExist()
        }
    }
}
