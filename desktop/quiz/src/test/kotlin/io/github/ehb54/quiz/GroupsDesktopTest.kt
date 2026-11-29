package io.github.ehb54.quiz

import androidx.compose.ui.test.hasAnyAncestor
import androidx.compose.ui.test.hasClickAction
import androidx.compose.ui.test.hasSetTextAction
import androidx.compose.ui.test.hasText
import androidx.compose.ui.test.isDialog
import androidx.compose.ui.test.junit4.v2.createComposeRule
import androidx.compose.ui.test.onAllNodesWithText
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performTextReplacement
import io.github.ehb54.core.desktop.AppTheme
import io.github.ehb54.core.desktop.Application
import io.github.ehb54.core.desktop.BuildInfo
import io.github.ehb54.quiz.data.QuizStore
import io.github.ehb54.quiz.model.Quiz
import io.github.ehb54.quiz.ui.QuizApp
import org.junit.Rule
import org.junit.Test
import org.junit.rules.TemporaryFolder

/**
 * Moving quizzes between groups, and making one in a group. On the desktop,
 * since a text field in a dialog keeps Robolectric's Compose from going idle;
 * opening groups, searching and filtering are in the Android app's GroupsUiTest.
 */
class GroupsDesktopTest {
    @get:Rule
    val compose = createComposeRule()

    @get:Rule
    val folder = TemporaryFolder()

    private fun waitForText(text: String) = compose.waitUntil(15_000) {
        compose.onAllNodesWithText(text, substring = true).fetchSemanticsNodes().isNotEmpty()
    }

    private fun gone(text: String) = compose.onNodeWithText(text).assertDoesNotExist()

    private fun openGroup(name: String) {
        waitForText(name)
        compose.onNode(hasText(name) and hasClickAction()).performClick()
        waitForText("Search in $name")
    }

    private fun back() {
        compose.onNodeWithContentDescription("Back").performClick()
        compose.waitForIdle()
    }

    /** Opens the quiz [name] in the list and its Move to group dialog. */
    private fun move(name: String) {
        compose.onNodeWithText(name).performClick()
        waitForText("Start (")
        compose.onNodeWithContentDescription("More options").performClick()
        compose.onNodeWithText("Move to group…").performClick()
        waitForText("A slash puts a group in a group")
    }

    @Test
    fun quizzesCanBeMovedAndMadeInGroups() {
        val app = Application("Quiz", folder.root)
        val store = QuizStore(app.filesDir)
        store.saveQuiz(Quiz("nouns", "History nouns", source = "History nouns.xlsx#History nouns").addCard("a", "b"))
        store.saveQuiz(Quiz("words", "My words").addCard("a", "b"))
        compose.setContent {
            AppTheme {
                QuizApp(BuildInfo("test", 1, "now"))
            }
        }

        // To a group of any name, here a new one in German.
        waitForText("My words")
        move("My words")
        compose.onNode(hasSetTextAction() and hasAnyAncestor(isDialog())).performTextReplacement("German / Own")
        compose.onNodeWithText("Move").performClick()
        waitForText("Moved to German / Own.")
        back()
        waitForText("2 groups · 2 quizzes")
        gone("My words")

        // A sample too, to a group picked from the list.
        openGroup("German")
        openGroup("History")
        move("History nouns")
        compose.onNodeWithText("German / Own").performClick()
        compose.onNodeWithText("Move").performClick()
        back()
        // Its emptied group is gone, so the list is in the one around it.
        waitForText("Search in German")
        gone("History")
        openGroup("Own")
        waitForText("History nouns")

        // Out of every group.
        move("My words")
        compose.onNodeWithText("No group").performClick()
        compose.onNodeWithText("Move").performClick()
        waitForText("Moved out of its group.")
        back()
        gone("My words")
        back()
        back()
        waitForText("My words")

        // A new quiz goes in the group it is made in.
        openGroup("German")
        compose.onNodeWithContentDescription("New quiz").performClick()
        compose.onNode(hasSetTextAction() and hasAnyAncestor(isDialog())).performTextReplacement("New words")
        compose.onNodeWithText("OK").performClick()
        waitForText("New words")
        back()
        waitForText("Search in German")
        compose.onNodeWithText("New words").assertExists()
    }
}
