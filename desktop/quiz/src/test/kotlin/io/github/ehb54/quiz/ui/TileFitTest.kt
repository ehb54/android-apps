package io.github.ehb54.quiz.ui

import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.SnackbarHostState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.semantics.SemanticsActions
import androidx.compose.ui.semantics.SemanticsNode
import androidx.compose.ui.semantics.SemanticsProperties
import androidx.compose.ui.semantics.getOrNull
import androidx.compose.ui.test.DesktopComposeUiTest
import androidx.compose.ui.test.ExperimentalTestApi
import androidx.compose.ui.test.SemanticsMatcher
import androidx.compose.ui.test.v2.runDesktopComposeUiTest
import androidx.compose.ui.text.TextLayoutResult
import androidx.compose.ui.unit.Density
import androidx.compose.ui.unit.dp
import io.github.ehb54.core.desktop.AppTheme
import io.github.ehb54.core.desktop.Application
import io.github.ehb54.quiz.engine.MatchSession
import io.github.ehb54.quiz.engine.startMatch
import io.github.ehb54.quiz.engine.startPickSession
import io.github.ehb54.quiz.model.Direction
import io.github.ehb54.quiz.model.Quiz
import io.github.ehb54.quiz.model.QuizMode
import io.github.ehb54.quiz.model.QuizSettings
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.rules.TemporaryFolder
import kotlin.random.Random

/**
 * No tile cuts its text off, whatever its length and the screen. The desktop
 * lays text out for real (Robolectric's legacy graphics do not), so the phone's
 * screen, a Galaxy S8+, is measured here.
 */
@OptIn(ExperimentalTestApi::class)
class TileFitTest {
    @get:Rule
    val folder = TemporaryFolder()

    private val questions = quiz(
        "Which civilization impulse came from the Spirit of Motion on the planet ancient astronomy called Mercury?" to
            "the Buddha's",
        "What must be driven wholly out of the soul, at least for moments, to gain the planets' impression?" to
            "sympathies and antipathies cherished for our own sake",
        "To what does Steiner compare the bringing forth of offspring by the beings of the Third Hierarchy?" to
            "a being that saw only light and dark and starts to see color",
        "To what human activity are the Seraphim's dealings between planet and heavenly bodies compared?" to
            "conversation",
        "What do the Cherubim and Seraphim do together?" to
            "to bring the earth into right relation with other heavenly bodies",
        "Who are the Thrones?" to "the Spirits of Will",
    )

    private val essays = quiz(
        *Array(6) { card -> List(60) { "question$card" }.joinToString(" ") to List(50) { "answer$card" }.joinToString(" ") },
    )

    private val words = quiz(
        "die Hand" to "hand", "der Fuß" to "foot", "das Auge" to "eye",
        "das Ohr" to "ear", "der Mund" to "mouth", "die Nase" to "nose",
    )

    @Test
    fun matchShowsLongQuestionsWholeOnOneScreen() = onPhone {
        showMatch(questions)
        assertWhole(12)
        assertTrue("the tiles fit the screen", tiles().maxOf { it.bottom() } <= SCREEN_BOTTOM)
    }

    @Test
    fun matchShowsLongQuestionsWholeLyingDown() = onPhone(upright = false) {
        showMatch(questions)
        assertWhole(12)
    }

    @Test
    fun matchShowsLongQuestionsWholeInLargeType() = onPhone {
        showMatch(questions, fontScale = 1.6f)
        assertWhole(12)
    }

    @Test
    fun matchShowsEssaysWhole() = onPhone {
        showMatch(essays)
        assertWhole(12)
    }

    @Test
    fun matchLeavesShortWordsAsTheyWere() = onPhone {
        showMatch(words)
        assertWhole(12)
        assertEquals(List(12) { 80f }, tiles().map { it.size.height / PX })
        assertEquals(setOf(14f), texts().map { it.layoutInput.style.fontSize.value }.toSet())
    }

    @Test
    fun matchShowsLongHintsWhole() = onPhone {
        val hinted = words.copy(cards = words.cards.map { it.copy(hint = "A hint that runs to several lines on a tile this narrow, ${it.a}") })
        showMatch(hinted) { it.copy(peekedLeft = it.left.toSet()) }
        assertWhole(18)
    }

    @Test
    fun matchShowsWhatAPairedSoundSaysWhole() = onPhone {
        val says = "Das ist ein ziemlich langer Satz, den man hören kann, wenn man nur will."
        val spoken = words.copy(cards = words.cards.map { it.copy(a = says, mediaA = "${it.id}.mp3") })
        showMatch(spoken, paired = 3)
        val shown = texts().single { it.layoutInput.text.text == says }
        assertFalse("cut off at ${shown.layoutInput.style.fontSize}", shown.didOverflowHeight)
        assertFalse("shortened", (0 until shown.lineCount).any(shown::isLineEllipsized))
        assertEquals(List(12) { 80f }, tiles().map { it.size.height / PX })
    }

    @Test
    fun pickShowsLongQuestionsWhole() = onPhone {
        showPick(questions)
        assertWhole(6)
    }

    @Test
    fun pickShowsEssaysWhole() = onPhone {
        showPick(essays)
        assertWhole(6)
    }

    @Test
    fun pickLeavesShortWordsAsTheyWere() = onPhone {
        showPick(words)
        assertWhole(6)
        assertEquals(List(6) { 64f }, tiles().map { it.size.height / PX })
        assertEquals(setOf(16f), texts().map { it.layoutInput.style.fontSize.value }.toSet())
    }

    private fun quiz(vararg pairs: Pair<String, String>) =
        pairs.fold(Quiz("id", "Quiz")) { quiz, (a, b) -> quiz.addCard(a, b) }

    private fun onPhone(upright: Boolean = true, test: DesktopComposeUiTest.() -> Unit) {
        val (width, height) = if (upright) 1080 to 2220 else 2220 to 1080
        runDesktopComposeUiTest(width = width, height = height) { test() }
    }

    private fun DesktopComposeUiTest.showMatch(
        quiz: Quiz,
        fontScale: Float = 1f,
        paired: Long? = null,
        change: (MatchSession) -> MatchSession = { it },
    ) {
        val set = quiz.copy(settings = QuizSettings(mode = QuizMode.Match))
        val session = change(startMatch(set, Random(1))!!)
        show(fontScale) { vm ->
            MatchScreen(set, session, null, paired?.let { it to it }, emptyList(), folder.root, SnackbarHostState(), vm)
        }
    }

    /** Asks side B with six side As to choose from: the long side. */
    private fun DesktopComposeUiTest.showPick(quiz: Quiz) {
        val set = quiz.copy(settings = QuizSettings(mode = QuizMode.Pick, direction = Direction.BToA, choices = 6))
        val session = startPickSession(set, Random(1))!!
        show(1f) { vm ->
            PickScreen(set, session, null, false, emptyList(), folder.root, SnackbarHostState(), vm)
        }
    }

    private fun DesktopComposeUiTest.show(fontScale: Float, screen: @Composable (QuizViewModel) -> Unit) {
        val application = Application("Quiz", folder.root)
        setContent {
            // On the UI thread, as in the app.
            val vm = remember { QuizViewModel(application) }
            CompositionLocalProvider(LocalDensity provides Density(PX, fontScale)) {
                AppTheme {
                    CompositionLocalProvider(LocalSoundPlayer provides rememberSoundPlayer {}) {
                        // The phone's status and navigation bars.
                        Box(Modifier.fillMaxSize().padding(top = 24.dp, bottom = 48.dp)) { screen(vm) }
                    }
                }
            }
        }
        waitForIdle()
    }

    private fun DesktopComposeUiTest.tiles(): List<SemanticsNode> =
        onAllNodes(SemanticsMatcher("a tile") { it.isTile() }, useUnmergedTree = true).fetchSemanticsNodes()

    private fun SemanticsNode.isTile() =
        config.getOrNull(SemanticsProperties.TestTag)?.let { it.startsWith("tile:") || it.startsWith("choice:") } == true

    private fun SemanticsNode.bottom() = positionInRoot.y + size.height

    /** Every text on a tile, as laid out. */
    private fun DesktopComposeUiTest.texts(): List<TextLayoutResult> = tiles().flatMap { tile ->
        generateSequence(listOf(tile)) { nodes -> nodes.flatMap { it.children }.ifEmpty { null } }.flatten().mapNotNull { node ->
            val results = mutableListOf<TextLayoutResult>()
            node.config.getOrNull(SemanticsActions.GetTextLayoutResult)?.action?.invoke(results)
            results.firstOrNull()
        }
    }

    /** All [count] texts on tiles show in full. */
    private fun DesktopComposeUiTest.assertWhole(count: Int) {
        val texts = texts()
        assertEquals(count, texts.size)
        texts.forEach { text ->
            assertFalse("cut off: ${text.layoutInput.text}", text.didOverflowHeight)
            val widest = (0 until text.lineCount).maxOf { text.getLineRight(it) - text.getLineLeft(it) }
            assertTrue("too wide: ${text.layoutInput.text}", widest <= text.size.width + 1)
            assertFalse("shortened: ${text.layoutInput.text}", (0 until text.lineCount).any(text::isLineEllipsized))
        }
    }

    private companion object {
        /** The S8+: 1080 x 2220 pixels, 2.625 to the dp. */
        const val PX = 2.625f

        /** Above the navigation bar. */
        const val SCREEN_BOTTOM = 2220 - 48 * PX
    }
}
