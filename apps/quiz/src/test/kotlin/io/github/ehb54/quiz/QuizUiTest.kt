package io.github.ehb54.quiz

import android.content.Context
import androidx.compose.ui.semantics.SemanticsActions
import androidx.compose.ui.test.ComposeTimeoutException
import androidx.compose.ui.test.hasClickAction
import androidx.compose.ui.test.hasContentDescription
import androidx.compose.ui.test.hasScrollToIndexAction
import androidx.compose.ui.test.hasSetTextAction
import androidx.compose.ui.test.hasText
import androidx.compose.ui.test.isRoot
import androidx.compose.ui.test.junit4.ComposeTestRule
import androidx.compose.ui.test.junit4.v2.createEmptyComposeRule
import androidx.compose.ui.test.onAllNodesWithText
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollToNode
import androidx.compose.ui.test.performSemanticsAction
import androidx.compose.ui.test.performTextInput
import androidx.compose.ui.test.printToString
import androidx.test.core.app.ApplicationProvider
import io.github.ehb54.quiz.data.QuizStore
import io.github.ehb54.quiz.data.SampleLibrary
import io.github.ehb54.quiz.model.Quiz
import io.github.ehb54.quiz.model.QuizSettings
import org.junit.Rule
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode
import java.io.File
import java.util.concurrent.BlockingQueue

/**
 * Base for end-to-end tests of the app on Robolectric (the real Android
 * framework on the JVM), on a screen the size of the Galaxy S8+.
 *
 * Keep one test per class: a second test in the same JVM sees the previous
 * test's screen instead of its own, so the app's build file forks a JVM per
 * test class.
 * Native graphics mode aborts when pictures are decoded off the main thread,
 * hence the legacy mode.
 */
@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.LEGACY)
@Config(qualifiers = "w412dp-h846dp-xxhdpi")
abstract class QuizUiTest {
    @get:Rule
    val compose = createEmptyComposeRule()

    init {
        // The sample library reads the repository's samples/ folder instead of the download site.
        SampleLibrary.baseUrl = File("samples").absoluteFile.toURI().toString()
    }

    /** German words and their meanings, for [saveListeningQuiz]. */
    protected val listeningWords = listOf("die Hand" to "hand", "der Fuß" to "foot", "das Auge" to "eye")

    /**
     * Before the app starts, saves the quiz "Listening" in its store, as a zip's
     * "!hand.wav die Hand" sides give it: each card a word's sound with the word
     * for after the answer, then its meaning; card ids 1, 2, 3. With [hints],
     * each card's hint is "the hand" and so on.
     */
    protected fun saveListeningQuiz(settings: QuizSettings, hints: Boolean = false) {
        val store = QuizStore(ApplicationProvider.getApplicationContext<Context>().filesDir)
        store.mediaDir.mkdirs()
        var quiz = Quiz("listening", "Listening", settings = settings)
        for ((german, english) in listeningWords) {
            File(store.mediaDir, "$english.wav").writeBytes("RIFF....WAVE".toByteArray())
            quiz = quiz.addCard(german, english, mediaA = "$english.wav", hint = if (hints) "the $english" else "")
        }
        store.saveQuiz(quiz)
    }

    /**
     * Before the app starts, saves the quiz "Dictation" as the samples' dictation
     * zips give it ("!hand.wav ?hand" / "die Hand"): each card a word's sound,
     * then the word, with its English as the card's hint; card ids 1, 2, 3.
     */
    protected fun saveDictationQuiz(settings: QuizSettings) {
        val store = QuizStore(ApplicationProvider.getApplicationContext<Context>().filesDir)
        store.mediaDir.mkdirs()
        var quiz = Quiz("dictation", "Dictation", settings = settings)
        for ((german, english) in listeningWords) {
            File(store.mediaDir, "$english.wav").writeBytes("RIFF....WAVE".toByteArray())
            quiz = quiz.addCard("", german, mediaA = "$english.wav", hint = english)
        }
        store.saveQuiz(quiz)
    }

    /** Opens the quiz [name] from the quiz list and starts a session of its [cards] due cards. */
    protected fun startQuiz(name: String, cards: Int) {
        compose.waitForText(name)
        compose.onNodeWithText(name).performClick()
        compose.waitForText("Start ($cards cards due)")
        compose.onNodeWithText("Start ($cards cards due)").performClick()
        compose.waitForText("Round 1 · $cards left")
    }

    /** Opens the sample library from the quiz list and waits for its catalog. */
    protected fun openSamples() {
        compose.onNodeWithContentDescription("More options").performClick()
        compose.onNodeWithText("Sample quizzes…").performClick()
        compose.waitForText("Up to date with the download site.", substring = true)
    }

    /** In the quiz list or the sample library: opens the group [name]. */
    protected fun openGroup(name: String) {
        compose.waitForText(name)
        scrollListTo(name)
        compose.onNode(hasText(name) and hasClickAction()).performSemanticsAction(SemanticsActions.OnClick)
        compose.waitForText("Search in $name")
    }

    protected fun pressBack(times: Int = 1) = repeat(times) {
        compose.onNodeWithContentDescription("Back").performClick()
        compose.waitForIdle()
    }

    /** Types [text] in the search field of the quiz list or the sample library. */
    protected fun search(text: String) {
        compose.onNode(hasSetTextAction()).performTextInput(text)
        compose.waitForIdle()
    }

    /** In the sample library, in its group: adds the sample quiz [name] and waits until it is added. */
    protected fun addSample(name: String) {
        pressInList("Add $name")
        waitForMessage("Added $name.")
    }

    /**
     * Scrolls the list to the button described as [description] and presses it.
     * The press goes through the button's click action, not a tap: lists scroll
     * under the top bar, scrolling to a node counts that area as visible, and a
     * tap there lands on the bar.
     */
    protected fun pressInList(description: String) {
        compose.onNode(hasScrollToIndexAction()).performScrollToNode(hasContentDescription(description))
        compose.onNodeWithContentDescription(description).performSemanticsAction(SemanticsActions.OnClick)
    }

    /** Taps the mode or direction chip [label]; chips also show a due count ("Pick 2"). */
    protected fun tapChip(label: String) {
        compose.onNodeWithText("$label ", substring = true).performClick()
    }

    /** Waits for the message [text], then until it goes away: it covers the bottom of the screen. */
    protected fun waitForMessage(text: String) {
        compose.waitForText(text)
        compose.waitUntil(WAIT_MILLIS) { compose.onAllNodesWithText(text).fetchSemanticsNodes().isEmpty() }
    }

    /** In a session: reports [problem] with the flag in the top bar, with no note (see ReportForm.notes). */
    protected fun reportIssue(problem: String) {
        compose.onNodeWithContentDescription("Report an issue").performClick()
        compose.onNodeWithText(problem).performClick()
        compose.onNodeWithText("Send").performClick()
    }

    /** Scrolls the quiz list (or card list) until an item with [text] is on screen. */
    protected fun scrollListTo(text: String) {
        compose.onNode(hasScrollToIndexAction()).performScrollToNode(hasText(text))
    }

    /** Adds the Shapes sample, opens it and turns shuffle off: circle, square, triangle, ... */
    protected fun openShapesInOrder() {
        compose.waitForText("No quizzes yet", substring = true)
        openSamples()
        addSample("Shapes")
        compose.onNodeWithContentDescription("Back").performClick()
        compose.waitForText("6 cards · Type →6 · Pick →6 ←6 · Match 6")
        compose.onNodeWithText("Shapes").performClick()
        compose.waitForText("Start (6 cards due)")
        // The zip's "!circle.png" sides became pictures, not text.
        compose.onNodeWithText("!circle.png").assertDoesNotExist()
        compose.onNodeWithText("Shuffle").performClick()
    }
}

/**
 * When a wait gives up. Waits take as long as the machine does: on a busy one,
 * 4 seconds of the app's clock (a message's) can take well over 10 real ones.
 */
const val WAIT_MILLIS = 30_000L

fun ComposeTestRule.waitForText(text: String, substring: Boolean = false) {
    try {
        waitUntil(WAIT_MILLIS) { onAllNodesWithText(text, substring = substring).fetchSemanticsNodes().isNotEmpty() }
    } catch (e: ComposeTimeoutException) {
        val screen = onAllNodes(isRoot(), useUnmergedTree = true).printToString(maxDepth = Int.MAX_VALUE)
        throw AssertionError("\"$text\" never appeared. On screen:\n$screen", e)
    }
}

/**
 * The next report that [form] (a test's stand-in for the Google Form) gets,
 * as [what]. The test runs on the app's main thread, so the app does its own
 * work there (loading the waiting reports, say) only while the test lets it:
 * looking at [form] alone would not.
 */
fun ComposeTestRule.nextReport(form: BlockingQueue<Map<String, String>>, what: String): Map<String, String> {
    try {
        waitUntil(WAIT_MILLIS) {
            waitForIdle()
            form.isNotEmpty()
        }
    } catch (e: ComposeTimeoutException) {
        throw AssertionError("$what never came", e)
    }
    return form.poll()!!
}

fun ComposeTestRule.answer(text: String) {
    onNodeWithText("Answer").performTextInput(text)
    onNodeWithText("Check").performClick()
    waitForIdle()
}
