package io.github.ehb54.quiz

import androidx.compose.ui.test.hasAnyAncestor
import androidx.compose.ui.test.hasText
import androidx.compose.ui.test.isDialog
import androidx.compose.ui.test.onAllNodesWithText
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.test.core.app.ActivityScenario
import io.github.ehb54.quiz.model.QuizMode
import io.github.ehb54.quiz.model.QuizSettings
import org.junit.Test
import org.robolectric.shadows.ShadowMediaPlayer

/** A session's summary has the flag and About, as every screen does, and a back arrow to the quiz. */
class SummaryBackUiTest : QuizUiTest() {
    init {
        ShadowMediaPlayer.setMediaInfoProvider { ShadowMediaPlayer.MediaInfo(60_000, 0) }
    }

    @Test
    fun theSummaryHasABackArrowAndAbout() {
        saveDictationQuiz(QuizSettings(mode = QuizMode.Pick, shuffle = false, choices = 3))
        ActivityScenario.launch(MainActivity::class.java).use {
            startQuiz("Dictation", 3)
            for (word in listeningWords.map { it.first }) {
                compose.waitForText(word)
                compose.onNodeWithText(word).performClick()
                compose.waitForIdle()
            }
            compose.waitForText("Done")
            compose.onNodeWithContentDescription("Report an issue").assertExists()

            // About, from the ⋮ menu.
            compose.onNodeWithContentDescription("More options").performClick()
            compose.onNodeWithText("About").performClick()
            compose.waitForText("Version ${BuildConfig.VERSION_NAME}", substring = true)
            compose.onNode(hasText("OK") and hasAnyAncestor(isDialog())).performClick()
            compose.waitUntil(WAIT_MILLIS) {
                compose.onAllNodesWithText("Version ", substring = true).fetchSemanticsNodes().isEmpty()
            }

            // The back arrow goes back to the quiz.
            compose.onNodeWithContentDescription("Back").performClick()
            compose.waitForText("Shuffle")
        }
    }
}
