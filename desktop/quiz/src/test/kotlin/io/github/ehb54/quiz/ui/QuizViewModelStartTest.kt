package io.github.ehb54.quiz.ui

import io.github.ehb54.core.desktop.Application
import kotlinx.coroutines.CoroutineDispatcher
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.Runnable
import kotlinx.coroutines.test.resetMain
import kotlinx.coroutines.test.setMain
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Before
import org.junit.Rule
import org.junit.Test
import org.junit.rules.TemporaryFolder
import java.util.concurrent.Executors
import kotlin.coroutines.CoroutineContext

/**
 * The view model starts loading in its constructor, and on a busy device the
 * disk can answer before the constructor is done (seen 2026-11-29: loading
 * failed on a property not set up yet, and the app stayed at its start).
 */
@OptIn(ExperimentalCoroutinesApi::class)
class QuizViewModelStartTest {
    @get:Rule
    val folder = TemporaryFolder()

    private val main = Executors.newSingleThreadExecutor()

    /** Holds up whoever starts something on the main thread until that had time to finish. */
    private val slowStart = object : CoroutineDispatcher() {
        override fun dispatch(context: CoroutineContext, block: Runnable) {
            main.execute(block)
            if (Thread.currentThread() === constructing) Thread.sleep(500)
        }
    }

    private val constructing = Thread.currentThread()

    @Before
    fun setUp() = Dispatchers.setMain(slowStart)

    @After
    fun tearDown() {
        Dispatchers.resetMain()
        main.shutdown()
    }

    @Test
    fun loadsEvenIfTheDiskAnswersDuringTheConstructor() {
        val vm = QuizViewModel(Application("Quiz", folder.root))
        val end = System.nanoTime() + 10_000_000_000
        while (vm.state.value.screen == Screen.Loading && System.nanoTime() < end) Thread.sleep(20)
        assertEquals(Screen.QuizList, vm.state.value.screen)
    }
}
