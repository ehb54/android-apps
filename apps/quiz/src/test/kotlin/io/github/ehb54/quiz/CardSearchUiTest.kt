package io.github.ehb54.quiz

import androidx.compose.ui.test.hasScrollToIndexAction
import androidx.compose.ui.test.hasTestTag
import androidx.compose.ui.test.hasText
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollToNode
import androidx.compose.ui.test.performTextInput
import androidx.test.core.app.ActivityScenario
import io.github.ehb54.quiz.model.QuizSettings
import io.github.ehb54.quiz.ui.CARD_SEARCH_TAG
import org.junit.Test

/**
 * A quiz's page searches its cards: either side's text or the hint, any case,
 * with ß as ss; the count says how many match.
 */
class CardSearchUiTest : QuizUiTest() {
    private val list get() = compose.onNode(hasScrollToIndexAction())

    private fun searchCards(text: String) {
        list.performScrollToNode(hasTestTag(CARD_SEARCH_TAG))
        compose.onNodeWithTag(CARD_SEARCH_TAG).performTextInput(text)
        compose.waitForIdle()
    }

    private fun clearSearch() {
        compose.onNodeWithContentDescription("Clear search").performClick()
        compose.waitForIdle()
    }

    @Test
    fun aQuizPageFindsCardsByEitherSideOrTheHint() {
        // die Hand / hand, der Fuß / foot, das Auge / eye; hints "the hand" and so on.
        saveListeningQuiz(QuizSettings(), hints = true)
        ActivityScenario.launch(MainActivity::class.java).use {
            compose.waitForText("Listening")
            compose.onNodeWithText("Listening").performClick()
            compose.waitForText("Start (3 cards due)")
            list.performScrollToNode(hasText("das Auge"))

            // Side B.
            searchCards("FOOT")
            compose.waitForText("1 card")
            list.performScrollToNode(hasText("der Fuß"))
            compose.onNodeWithText("die Hand").assertDoesNotExist()
            compose.onNodeWithText("das Auge").assertDoesNotExist()
            clearSearch()
            compose.onNodeWithText("1 card").assertDoesNotExist()

            // Side A, ß typed as ss.
            searchCards("fuss")
            compose.waitForText("1 card")
            list.performScrollToNode(hasText("der Fuß"))
            clearSearch()

            // The hints, which no side holds.
            searchCards("the")
            compose.waitForText("3 cards")
            clearSearch()

            searchCards("nose")
            compose.waitForText("Nothing matches.")
            compose.onNodeWithText("der Fuß").assertDoesNotExist()
        }
    }
}
