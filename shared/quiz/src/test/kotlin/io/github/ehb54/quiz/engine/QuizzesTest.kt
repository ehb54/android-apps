package io.github.ehb54.quiz.engine

import io.github.ehb54.quiz.model.Quiz
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertSame
import org.junit.Test

class QuizzesTest {
    private val nouns = Quiz("1", "nouns", source = "History.xlsx#nouns")
    private val articles = Quiz("2", "Articles", source = "History.xlsx#articles")
    private val mine = Quiz("3", "mine")
    private val quizzes = Quizzes(listOf(nouns, mine, articles))

    private fun Quizzes.names() = map { it.name }

    /** Every quiz is found by its id and its sample, where the list has it. */
    private fun assertFound(quizzes: Quizzes) = quizzes.forEach { quiz ->
        assertSame(quiz, quizzes.quiz(quiz.id))
        quiz.source?.let { assertSame(quiz, quizzes.from(it)) }
    }

    @Test
    fun theyAreInOrderOfTheirNamesWhateverTheCase() {
        assertEquals(listOf("Articles", "mine", "nouns"), quizzes.names())
        assertEquals("a list like any other", listOf(articles, mine, nouns), quizzes)
    }

    @Test
    fun aQuizIsFoundByItsIdOrItsSample() {
        assertFound(quizzes)
        assertNull(quizzes.quiz("4"))
        assertNull(quizzes.from("History.xlsx#verbs"))
        assertNull(Quizzes().quiz("1"))
    }

    @Test
    fun addedQuizzesTakeTheirPlaces() {
        val more = quizzes + listOf(Quiz("4", "Zebras", source = "Zoo.qzx"), Quiz("5", "bears"))
        assertEquals(listOf("Articles", "bears", "mine", "nouns", "Zebras"), more.names())
        assertFound(more)
        assertEquals("the list before stays as it was", 3, quizzes.size)
    }

    @Test
    fun aChangedQuizIsFoundInstead() {
        assertFound(quizzes) // The indexes are made before the changes share them.
        val hearted = quizzes.with(mine.copy(favorite = true))
        assertEquals(quizzes.names(), hearted.names())
        assertEquals(true, hearted.quiz("3")!!.favorite)
        assertFound(hearted)

        val renamed = hearted.with(mine.copy(name = "Zebras"))
        assertEquals(listOf("Articles", "nouns", "Zebras"), renamed.names())
        assertFound(renamed)

        val fromSample = renamed.with(mine.copy(name = "Zebras", source = "Zoo.qzx"))
        assertEquals("3", fromSample.from("Zoo.qzx")!!.id)
        assertFound(fromSample)

        assertSame("not one of them", quizzes, quizzes.with(Quiz("4", "new")))
    }

    @Test
    fun quizzesTakenOutAreGone() {
        val left = quizzes.without(setOf("1", "3"))
        assertEquals(listOf("Articles"), left.names())
        assertNull(left.quiz("1"))
        assertNull(left.from(nouns.source!!))
        assertFound(left)
    }
}
