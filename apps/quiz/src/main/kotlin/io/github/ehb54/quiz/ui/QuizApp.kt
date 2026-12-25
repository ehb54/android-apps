package io.github.ehb54.quiz.ui

import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.material3.SnackbarHostState
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import io.github.ehb54.core.ui.BuildInfo
import io.github.ehb54.quiz.data.ReportScreen
import io.github.ehb54.quiz.engine.allGroups
import io.github.ehb54.quiz.engine.path

/** Shows the screen the view model is on; a running session always comes back to it. */
@Composable
fun QuizApp(info: BuildInfo, vm: QuizViewModel = viewModel()) {
    val state by vm.state.collectAsStateWithLifecycle()
    val snackbar = remember { SnackbarHostState() }
    LaunchedEffect(vm) {
        vm.messages.collect { snackbar.showSnackbar(it) }
    }
    CompositionLocalProvider(
        LocalSoundPlayer provides rememberSoundPlayer(vm::soundFailed),
        LocalBuildInfo provides info,
    ) {
        CurrentScreen(state, vm, snackbar)
    }
}

@Composable
private fun CurrentScreen(state: UiState, vm: QuizViewModel, snackbar: SnackbarHostState) {
    // A card answered right that shows more once answered comes first, even before a session's summary.
    val after = state.after
    val afterQuiz = state.quiz(after?.quizId)
    val afterCard = after?.let { afterQuiz?.card(it.cardId) }
    if (after != null && afterQuiz != null && afterCard != null) {
        AfterAnswerScreen(
            afterQuiz.name,
            afterCard,
            after.direction,
            afterQuiz.settings.soundAfter,
            vm.mediaDir,
            hints = afterQuiz.cards.any { it.hint.isNotBlank() },
            onReport = { problem, note -> vm.report(problem, note) },
            onNext = vm::next,
        )
        return
    }
    when (val screen = state.screen) {
        Screen.Loading -> Unit
        Screen.QuizList -> QuizListScreen(
            quizzes = state.quizzes,
            browse = state.browse,
            snackbar = snackbar,
            onOpen = vm::openQuiz,
            onCreate = vm::createQuiz,
            onImport = vm::importQuiz,
            onSamples = vm::openSamples,
            onBrowse = vm::browse,
            onReport = { problem, note -> vm.reportScreen(ReportScreen.QuizList, null, problem, note) },
            onDeleteGroup = vm::deleteGroup,
        )
        is Screen.QuizDetail -> {
            val quiz = state.quiz(screen.quizId)
            if (quiz != null) {
                QuizDetailScreen(quiz, { allGroups(state.quizzes.map { it.path }) }, vm, snackbar)
            } else {
                LaunchedEffect(screen) { vm.showList() }
            }
        }
        is Screen.Reading -> {
            val quiz = state.quiz(screen.quizId)
            if (quiz != null) {
                ReadingScreen(
                    quiz,
                    onClose = { paragraph -> vm.closeText(quiz.id, paragraph) },
                    onReport = { problem, note -> vm.reportScreen(ReportScreen.Reading, quiz.id, problem, note) },
                )
            } else {
                LaunchedEffect(screen) { vm.showList() }
            }
        }
        Screen.Asking -> {
            val session = state.session
            val quiz = state.quiz(session?.quizId)
            val shown = session?.speed?.shown
            when {
                session == null || quiz == null -> Unit
                shown != null -> SpeedLevelScreen(quiz, session, shown, vm)
                session.picking -> PickScreen(quiz, session, state.feedback, state.paused, state.seen, vm.mediaDir, snackbar, vm)
                else -> AskingScreen(quiz, session, state.feedback, state.revealed, state.paused, state.seen, vm.mediaDir, snackbar, vm)
            }
        }
        Screen.Matching -> {
            val match = state.match
            val quiz = state.quiz(match?.quizId)
            if (match != null && quiz != null) {
                MatchScreen(quiz, match, state.mismatch, state.paired, state.seen, vm.mediaDir, snackbar, vm)
            }
        }
        Screen.Samples -> SamplesScreen(state, vm, snackbar)
        Screen.Done -> state.summary?.let { summary ->
            DoneScreen(summary, state.quiz(summary.quizId)?.name.orEmpty(), vm::closeSummary) { problem, note ->
                vm.reportScreen(ReportScreen.Summary, summary.quizId, problem, note)
            }
        }
    }
}
