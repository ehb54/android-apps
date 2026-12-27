package io.github.ehb54.quiz

import android.content.Context
import androidx.compose.ui.test.hasAnyAncestor
import androidx.compose.ui.test.hasClickAction
import androidx.compose.ui.test.hasText
import androidx.compose.ui.test.isDialog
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
import org.robolectric.shadows.ShadowSystemClock
import java.time.Duration

/**
 * A tap on the title in a top bar, where a long name is cut off, shows it whole,
 * with the group it is in, and so does a session's ⋮ menu; a timed card's clock
 * stops meanwhile.
 */
class FullTitleUiTest : QuizUiTest() {
    private val name = "GA 139 02 The Gospel of St. Mark, second lecture: a name far too long for a top bar"
    private val volume = "GA 139 The Gospel of St. Mark"

    /**
     * Taps [title] in the top bar, or picks it from the ⋮ [menu], looks for the group
     * it is [inGroup], does [meanwhile] and closes it.
     */
    private fun showTitle(title: String, inGroup: String?, menu: Boolean = false, meanwhile: () -> Unit = {}) {
        val ok = hasText("OK") and hasAnyAncestor(isDialog())
        if (menu) {
            compose.onNodeWithContentDescription("More options").performClick()
            compose.onNodeWithText("Show the full title").performClick()
        } else {
            compose.onNode(hasText(title) and hasClickAction()).performClick()
        }
        compose.waitUntil(WAIT_MILLIS) { compose.onAllNodes(ok).fetchSemanticsNodes().isNotEmpty() }
        compose.onNode(hasText(title) and hasAnyAncestor(isDialog())).assertExists()
        if (inGroup != null) compose.onNode(hasText(inGroup) and hasAnyAncestor(isDialog())).assertExists()
        meanwhile()
        compose.onNode(ok).performClick()
        compose.waitUntil(WAIT_MILLIS) { compose.onAllNodes(ok).fetchSemanticsNodes().isEmpty() }
    }

    @Test
    fun aTapShowsTheWholeTitle() {
        val settings = QuizSettings(mode = QuizMode.Typed, shuffle = false, timerSeconds = 60)
        QuizStore(ApplicationProvider.getApplicationContext<Context>().filesDir)
            .saveQuiz(Quiz("q", name, group = listOf("GA", volume), settings = settings).addCard("a", "one").addCard("b", "two"))
        ActivityScenario.launch(MainActivity::class.java).use {
            openGroup("GA")
            showTitle("GA", inGroup = null)
            openGroup(volume)
            showTitle(volume, inGroup = "GA")

            compose.onNodeWithText(name).performClick()
            compose.waitForText("Start (2 cards due)")
            showTitle(name, inGroup = "GA › $volume")

            // In a session, ten minutes with the title open do not count: the answer is in time.
            compose.onNodeWithText("Start (2 cards due)").performClick()
            compose.waitForText("Round 1 · 2 left")
            showTitle(name, inGroup = "GA › $volume") { ShadowSystemClock.advanceBy(Duration.ofMinutes(10)) }
            showTitle(name, inGroup = "GA › $volume", menu = true) { ShadowSystemClock.advanceBy(Duration.ofMinutes(10)) }
            compose.answer("one")
            compose.waitForText("Round 1 · 1 left")
            // Without the title open they do.
            ShadowSystemClock.advanceBy(Duration.ofMinutes(10))
            compose.answer("two")
            compose.waitForText("Too slow. Try again.")
        }
    }
}
