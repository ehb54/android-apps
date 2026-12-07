package io.github.ehb54.quiz

import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.test.core.app.ActivityScenario
import org.junit.Test

/**
 * A quiz with a text, as the German reading samples bring their tales: its page offers
 * Read the text, which shows the tale; Back returns to the page.
 */
class ReadTextUiTest : QuizUiTest() {
    @Test
    fun aTaleIsReadFromItsQuizPage() {
        ActivityScenario.launch(MainActivity::class.java).use {
            compose.waitForText("No quizzes yet", substring = true)
            openSamples()
            search("Fuchs")
            addSample("1.1b Der Fuchs und das Pferd")
            pressBack(2)

            search("Fuchs")
            compose.waitForText("1.1b Der Fuchs und das Pferd")
            compose.onNodeWithText("1.1b Der Fuchs und das Pferd").performClick()
            compose.waitForText("Read the text")
            compose.onNodeWithText("Read the text").performClick()

            // The tale's heading, then the tale, in today's spelling.
            compose.waitForText("Der Fuchs und das Pferd")
            compose.waitForText("Es hatte ein Bauer ein treues Pferd", substring = true)
            compose.onNodeWithText("Read the text").assertDoesNotExist()

            pressBack()
            compose.waitForText("Read the text")
            compose.onNodeWithText("Es hatte ein Bauer ein treues Pferd", substring = true).assertDoesNotExist()
        }
    }
}
