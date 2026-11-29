package io.github.ehb54.quiz

import android.content.Context
import androidx.compose.ui.test.assertIsSelected
import androidx.compose.ui.test.hasText
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.test.core.app.ActivityScenario
import androidx.test.core.app.ApplicationProvider
import io.github.ehb54.quiz.data.QuizStore
import io.github.ehb54.quiz.model.Quiz
import org.junit.Test

/**
 * The quiz list: quizzes in groups that open like folders (samples added
 * before there were groups too), and a search and filters that list them flat.
 * Moving a quiz is tested on the desktop (GroupsDesktopTest): a text field in
 * a dialog keeps Robolectric's Compose from going idle.
 */
class GroupsUiTest : QuizUiTest() {
    private fun save(name: String, source: String? = null, picture: String? = null) {
        val store = QuizStore(ApplicationProvider.getApplicationContext<Context>().filesDir)
        store.saveQuiz(Quiz(name, name, source = source).addCard("a", "b", mediaA = picture))
    }

    private fun exists(name: String, text: String) = compose.onNode(hasText(name) and hasText(text)).assertExists()

    @Test
    fun quizzesAreInGroupsAndCanBeFoundFlat() {
        save("History nouns", source = "History nouns.xlsx#History nouns")
        save("Goethe nouns", source = "Goethe nouns.xlsx#Goethe nouns")
        save("GA 013 01 Occult science", source = "GA 013 Occult Science.xlsx#GA 013 01 Occult science")
        save("Faces", picture = "face.png")
        save("My words")
        ActivityScenario.launch(MainActivity::class.java).use { scenario ->
            // The top: the groups, with what they hold, and the quizzes in none.
            compose.waitForText("German")
            exists("German", "2 groups · 2 quizzes")
            exists("GA", "1 group · 1 quiz")
            compose.onNodeWithText("My words").assertExists()
            compose.onNodeWithText("History nouns").assertDoesNotExist()

            openGroup("German")
            exists("History", "1 quiz")
            openGroup("History")
            compose.onNodeWithText("German").assertExists() // the group around it, under the title
            compose.onNodeWithText("History nouns").performClick()
            compose.waitForText("Start (1 card due)")
            // Back from a quiz is to its group; Back from a group to the one around it.
            scenario.onActivity { it.onBackPressedDispatcher.onBackPressed() }
            compose.waitForText("Search in History")
            scenario.onActivity { it.onBackPressedDispatcher.onBackPressed() }
            compose.waitForText("Search in German")
            pressBack()
            compose.waitForText("My words")

            // Searching looks through all groups, and says where each quiz is.
            search("nouns")
            compose.waitForText("2 quizzes")
            exists("History nouns", "German › History")
            exists("Goethe nouns", "German › Goethe")
            compose.onNodeWithText("My words").assertDoesNotExist()
            // Filters narrow it further, and stay in sight while in use.
            compose.onNodeWithText("Filters").performClick()
            compose.onNodeWithText("Pictures").performClick()
            compose.waitForText("Nothing matches.")
            compose.onNodeWithContentDescription("Clear search").performClick()
            compose.waitForText("My words")
            compose.onNodeWithText("Pictures").performClick()
            compose.waitForText("1 quiz")
            compose.onNodeWithText("Faces").assertExists()
            compose.onNodeWithText("Filters").performClick()
            compose.onNodeWithText("Pictures").assertIsSelected()
            // Back leaves the flat view.
            scenario.onActivity { it.onBackPressedDispatcher.onBackPressed() }
            compose.waitForText("German")
            compose.onNodeWithText("Started").assertDoesNotExist()
            compose.onNodeWithText("Filters").performClick()
            compose.onNodeWithText("Started").performClick()
            compose.waitForText("Nothing matches.")
            compose.onNodeWithText("Started").performClick()
            compose.onNodeWithText("Due now").performClick()
            compose.waitForText("5 quizzes")
            compose.onNodeWithContentDescription("Clear search").performClick()

            // Within a group, only the group is searched.
            openGroup("German")
            search("a")
            compose.waitForText("2 quizzes")
            compose.onNodeWithContentDescription("Clear search").performClick()
            pressBack()
        }
    }
}
