package io.github.ehb54.quiz.ui

import io.github.ehb54.core.desktop.Application
import io.github.ehb54.quiz.data.QuizStore
import io.github.ehb54.quiz.data.SampleLibrary
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.asCoroutineDispatcher
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.toList
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.test.resetMain
import kotlinx.coroutines.test.setMain
import kotlinx.coroutines.withContext
import kotlinx.coroutines.withTimeout
import kotlinx.coroutines.withTimeoutOrNull
import kotlinx.coroutines.yield
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Before
import org.junit.Rule
import org.junit.Test
import org.junit.rules.TemporaryFolder
import java.util.concurrent.Executors

/**
 * Adding many samples stays quick: a workbook's quizzes come to the list
 * together, and the messages do not queue up behind them.
 */
@OptIn(ExperimentalCoroutinesApi::class)
class AddSamplesTest {
    @get:Rule
    val folder = TemporaryFolder()

    private val main = Executors.newSingleThreadExecutor()

    @Before
    fun setUp() {
        Dispatchers.setMain(main.asCoroutineDispatcher())
        SampleLibrary.baseUrl = System.getProperty("quiz.samples")
    }

    @After
    fun tearDown() {
        SampleLibrary.baseUrl = SampleLibrary.SITE
        Dispatchers.resetMain()
        main.shutdown()
    }

    private suspend fun QuizViewModel.waitFor(condition: (UiState) -> Boolean) = withTimeout(30_000) { state.first(condition) }

    @Test
    fun aFilesQuizzesComeTogetherAndOneMessageTellsOfAllThatWait() = runBlocking {
        val app = Application("Quiz", folder.root)
        val vm = QuizViewModel(app)
        vm.waitFor { it.screen == Screen.QuizList }
        withContext(Dispatchers.Main) { vm.openSamples() }
        val catalog = vm.waitFor { it.library.catalog != null }.library.catalog!!
        fun sources(file: String) = catalog.files.single { it.file == file }.quizzes.map { it.source }

        val sizes = mutableListOf<Int>()
        val watching = launch(Dispatchers.Main) { vm.state.collect { sizes += it.quizzes.size } }
        for ((file, total) in listOf("History nouns.xlsx" to 3, "German starter.xlsx" to 5)) {
            withContext(Dispatchers.Main) { vm.addSamples(sources(file)) }
            vm.waitFor { it.quizzes.size == total && it.library.busy.isEmpty() }
            // That can be before the main thread is done with the file. The watcher runs there
            // too, so once it has noted the change, the message of the file is waiting as well.
            withContext(Dispatchers.Main) { withTimeout(10_000) { while (sizes.last() != total) yield() } }
        }
        watching.cancel()
        assertEquals("the list changed once a file", listOf(0, 3, 5), sizes.distinct())

        // No message was on show yet, so the first tells of both files, and nothing is left to say.
        val messages = mutableListOf<String>()
        withTimeoutOrNull(1_000) { vm.messages.toList(messages) }
        assertEquals(listOf("Added 5 sample quizzes."), messages)

        withTimeout(10_000) { while (QuizStore(app.filesDir).loadQuizzes().quizzes.size < 5) Thread.sleep(20) }
    }
}
