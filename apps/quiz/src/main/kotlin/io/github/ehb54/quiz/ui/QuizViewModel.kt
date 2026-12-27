package io.github.ehb54.quiz.ui

import android.app.Application
import android.content.ContentResolver
import android.net.Uri
import android.provider.OpenableColumns
import androidx.annotation.PluralsRes
import androidx.annotation.StringRes
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import io.github.ehb54.quiz.BuildConfig
import io.github.ehb54.quiz.R
import io.github.ehb54.quiz.data.QuizStore
import io.github.ehb54.quiz.data.Report
import io.github.ehb54.quiz.data.ReportForm
import io.github.ehb54.quiz.data.REPORT_NONE
import io.github.ehb54.quiz.data.ReportProblem
import io.github.ehb54.quiz.data.ReportScreen
import io.github.ehb54.quiz.data.SampleLibrary
import io.github.ehb54.quiz.data.parseFormLink
import io.github.ehb54.quiz.data.reportCards
import io.github.ehb54.quiz.data.reportMode
import io.github.ehb54.quiz.data.reportQuiz
import io.github.ehb54.quiz.data.sendReport
import io.github.ehb54.quiz.data.storeImage
import io.github.ehb54.quiz.data.storeSound
import io.github.ehb54.quiz.engine.AnswerTimes
import io.github.ehb54.quiz.engine.Filter
import io.github.ehb54.quiz.engine.MatchSession
import io.github.ehb54.quiz.engine.MatchStep
import io.github.ehb54.quiz.engine.Outcome
import io.github.ehb54.quiz.engine.PairOutcome
import io.github.ehb54.quiz.engine.Quizzes
import io.github.ehb54.quiz.engine.QzxCard
import io.github.ehb54.quiz.engine.QzxSide
import io.github.ehb54.quiz.engine.SampleCatalog
import io.github.ehb54.quiz.engine.SampleEntry
import io.github.ehb54.quiz.engine.SampleFile
import io.github.ehb54.quiz.engine.Session
import io.github.ehb54.quiz.engine.Step
import io.github.ehb54.quiz.engine.buildCatalog
import io.github.ehb54.quiz.engine.cardsFromSheet
import io.github.ehb54.quiz.engine.existing
import io.github.ehb54.quiz.engine.existingFavorites
import io.github.ehb54.quiz.engine.exportsAsZip
import io.github.ehb54.quiz.engine.formatGroup
import io.github.ehb54.quiz.engine.formatQzx
import io.github.ehb54.quiz.engine.formatSide
import io.github.ehb54.quiz.engine.goOn
import io.github.ehb54.quiz.engine.isIn
import io.github.ehb54.quiz.engine.isXlsx
import io.github.ehb54.quiz.engine.isZip
import io.github.ehb54.quiz.engine.pairTiles
import io.github.ehb54.quiz.engine.parseQzx
import io.github.ehb54.quiz.engine.parseSide
import io.github.ehb54.quiz.engine.path
import io.github.ehb54.quiz.engine.peek as peekCard
import io.github.ehb54.quiz.engine.peekTile as peekAtTile
import io.github.ehb54.quiz.engine.pickAnswer
import io.github.ehb54.quiz.engine.quizBundle
import io.github.ehb54.quiz.engine.readLimited
import io.github.ehb54.quiz.engine.readXlsx
import io.github.ehb54.quiz.engine.revealAnswer
import io.github.ehb54.quiz.engine.textFromSheet
import io.github.ehb54.quiz.engine.sampleGroup
import io.github.ehb54.quiz.engine.sampleTabs
import io.github.ehb54.quiz.engine.sha256
import io.github.ehb54.quiz.engine.startMatch
import io.github.ehb54.quiz.engine.startPickSession
import io.github.ehb54.quiz.engine.startSession
import io.github.ehb54.quiz.engine.startSpeedRun
import io.github.ehb54.quiz.engine.stopLevel
import io.github.ehb54.quiz.engine.submitAnswer
import io.github.ehb54.quiz.engine.unzip
import io.github.ehb54.quiz.engine.writeZip
import io.github.ehb54.quiz.model.Card
import io.github.ehb54.quiz.model.Direction
import io.github.ehb54.quiz.model.MediaKind
import io.github.ehb54.quiz.model.Quiz
import io.github.ehb54.quiz.model.QuizMode
import io.github.ehb54.quiz.model.QuizSettings
import io.github.ehb54.quiz.model.isSound
import io.github.ehb54.quiz.model.mediaKind
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.asCoroutineDispatcher
import kotlinx.coroutines.channels.Channel
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.mapNotNull
import kotlinx.coroutines.flow.receiveAsFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.io.File
import java.io.IOException
import java.io.OutputStream
import java.util.UUID
import java.util.concurrent.Executors

sealed interface Screen {
    data object Loading : Screen
    data object QuizList : Screen
    data class QuizDetail(val quizId: String) : Screen
    data class Reading(val quizId: String) : Screen
    data object Asking : Screen
    data object Matching : Screen
    data object Done : Screen
    data object Samples : Screen
}

enum class Feedback { Wrong, TooSlow }

/** A card just answered right whose sides carry more for after the answer (see [Card.hasAfter]). */
data class After(val quizId: String, val cardId: Long, val direction: Direction)

/** A card that was on screen in this session, as it was asked; for looking back. */
data class Seen(val cardId: Long, val direction: Direction)

/** How many cards a session keeps for looking back. */
const val LOOK_BACK = 10

/** Waiting issue reports are tried again this often while the app runs (and when the network is back). */
private const val REPORT_RETRY_MILLIS = 60_000L

/** Folder in assets with the built-in sample files. */
private const val SAMPLES = "samples"

/**
 * The sample library as the Samples screen shows it. [online]: the catalog
 * came from the download site just now (otherwise it is the last one seen,
 * or only the built-in samples). [busy]: sources being added or updated.
 */
data class LibraryState(
    val catalog: SampleCatalog? = null,
    val online: Boolean = false,
    val loading: Boolean = false,
    val busy: Set<String> = emptySet(),
)

/**
 * Where the quiz list or the sample library is: the group open ([path]), and
 * what narrows its flat view, which lists everything in the group that
 * matches, whatever groups it is in. [cleared] counts the search field's fresh starts.
 */
data class Browse(
    val path: List<String> = emptyList(),
    val query: String = "",
    val filters: Set<Filter> = emptySet(),
    val cleared: Int = 0,
    /** What Back goes to, when the group (or the one around it) was opened from a flat view: a favorite. */
    val from: Browse? = null,
) {
    val flat get() = query.isNotBlank() || filters.isNotEmpty()

    fun open(path: List<String>) = Browse(path, cleared = cleared + 1, from = takeIf { flat || from != null })

    fun clear() = copy(query = "", filters = emptySet(), cleared = cleared + 1)

    fun toggle(filter: Filter) = copy(filters = if (filter in filters) filters - filter else filters + filter)

    /** One step back: out of the flat view, else to where a favorite was opened, else to the group around this one. */
    fun back(): Browse = when {
        flat -> clear()
        from == null -> open(path.dropLast(1))
        // The group it was opened from is on show already: this one emptied meanwhile.
        !from.flat && from.path == path -> from.copy(cleared = cleared).back()
        else -> from.copy(cleared = cleared + 1)
    }
}

/** What the Done screen shows after a session. */
data class Summary(
    val quizId: String,
    val total: Int,
    val firstTry: Int,
    val misses: Int,
    val rounds: Int,
    val times: AnswerTimes,
    val confused: List<String>,
)

data class UiState(
    val quizzes: Quizzes = Quizzes(),
    /** The groups with a heart. */
    val favoriteGroups: Set<List<String>> = emptySet(),
    val screen: Screen = Screen.Loading,
    val session: Session? = null,
    val feedback: Feedback? = null,
    val revealed: Boolean = false,
    /** A timed session's clock is stopped and its card hidden until Resume. */
    val paused: Boolean = false,
    val match: MatchSession? = null,
    /** The last pair tried in match mode, when it was wrong: (side A card, side B card). */
    val mismatch: Pair<Long, Long>? = null,
    /** The card shown whole after a right answer, before the next card. */
    val after: After? = null,
    /**
     * Match mode: a right pair whose card shows more once paired (side A card,
     * side B card), on show on its tiles until [QuizViewModel.showedPair].
     */
    val paired: Pair<Long, Long>? = null,
    val summary: Summary? = null,
    val library: LibraryState = LibraryState(),
    /** Where the quiz list is; kept while a quiz is open. */
    val browse: Browse = Browse(),
    /** Where the sample library is. */
    val sampleBrowse: Browse = Browse(),
    /**
     * The cards this session has moved past, oldest first, at most [LOOK_BACK]:
     * answered in Type and Pick, gone by in Speed, paired in Match. Looking back
     * shows them, and changes nothing.
     */
    val seen: List<Seen> = emptyList(),
) {
    fun quiz(id: String?) = id?.let(quizzes::quiz)

    fun quizFrom(source: String) = quizzes.from(source)
}

/**
 * One thread for all disk reads and writes, in order. It belongs to the
 * process, not to a view model, so a change made just before the app closes
 * still reaches the disk, and a new view model loads only after it has.
 */
private val diskThread = Executors.newSingleThreadExecutor { Thread(it, "quiz-disk").apply { isDaemon = true } }
private val diskDispatcher = diskThread.asCoroutineDispatcher()

/**
 * Holds the quizzes and the running session for the UI. State changes happen
 * on the main thread; each change is then saved on the disk thread, so the
 * session survives the app being closed at any point.
 */
class QuizViewModel(application: Application) : AndroidViewModel(application) {
    private val store = QuizStore(application.filesDir)
    val mediaDir: File = store.mediaDir

    private val _state = MutableStateFlow(UiState())
    val state: StateFlow<UiState> = _state.asStateFlow()

    /** Messages to show one after another, each put in words when its turn comes; null for nothing to say after all. */
    private val _messages = Channel<() -> String?>(Channel.BUFFERED)
    val messages: Flow<String> = _messages.receiveAsFlow().mapNotNull { it() }

    private suspend fun load() {
        val (loaded, session, match) = withContext(diskDispatcher) {
            val loaded = store.loadQuizzes()
            if (loaded.unreadable.isEmpty()) {
                store.removeUnusedMedia(loaded.quizzes.flatMap { it.mediaFiles() }.toSet())
            }
            Triple(loaded, store.loadSession(), store.loadMatch())
        }
        val favoriteGroups = withContext(diskDispatcher) { store.loadFavoriteGroups() }
        // Reports that could not be sent before wait in the store.
        val waiting = withContext(diskDispatcher) { store.loadReports() }
        outbox = waiting + outbox
        late = waiting.size
        sendReports()
        val active = session?.takeIf { s -> !s.finished && loaded.quizzes.quiz(s.quizId) != null }
        val activeMatch = match?.takeIf { m -> !m.finished && loaded.quizzes.quiz(m.quizId) != null }
        _state.value = UiState(
            quizzes = loaded.quizzes,
            favoriteGroups = favoriteGroups,
            session = active,
            // A timed session waits for Resume when the app comes back to it.
            paused = active?.timed == true,
            match = activeMatch.takeIf { active == null },
            screen = when {
                active != null -> Screen.Asking
                activeMatch != null -> Screen.Matching
                else -> Screen.QuizList
            },
        )
        if (loaded.unreadable.isNotEmpty()) message(plural(R.plurals.unreadable_files, loaded.unreadable.size))
    }

    // Navigation

    fun openQuiz(id: String) = _state.update { it.copy(screen = Screen.QuizDetail(id)) }

    /** Opens the quiz [id]'s text to read, where reading it stopped. */
    fun readText(id: String) = _state.update { it.copy(screen = Screen.Reading(id)) }

    /** Back from reading the quiz [id]'s text to its page, keeping the [paragraph] at the top for next time. */
    fun closeText(id: String, paragraph: Int) {
        if (_state.value.quiz(id)?.readAt != paragraph) changeQuiz(id) { it.copy(readAt = paragraph) }
        openQuiz(id)
    }

    fun showList() = _state.update { it.copy(screen = Screen.QuizList) }

    fun browse(change: (Browse) -> Browse) = _state.update { it.copy(browse = change(it.browse)) }

    fun browseSamples(change: (Browse) -> Browse) = _state.update { it.copy(sampleBrowse = change(it.sampleBrowse)) }

    /** The group new and imported quizzes go in: the one open in the list. */
    private fun openGroup(): List<String>? =
        existing(_state.value.quizzes, _state.value.browse.path) { it.path }.takeIf { it.isNotEmpty() }

    // Quizzes and cards

    fun createQuiz(name: String) {
        val quiz = Quiz(UUID.randomUUID().toString(), uniqueName(name.trim()), group = openGroup())
        addQuiz(quiz)
        openQuiz(quiz.id)
    }

    fun renameQuiz(id: String, name: String) = changeQuiz(id) { it.copy(name = name.trim()) }

    /** Puts a quiz in the group [path]; empty for the top. */
    fun moveQuiz(id: String, path: List<String>) {
        changeQuiz(id) { it.copy(group = path) }
        dropLostFavorites()
        message(if (path.isEmpty()) text(R.string.moved_to_top) else text(R.string.moved_to, formatGroup(path)))
    }

    fun resetStats(id: String) = changeQuiz(id) { it.resetStats() }

    fun updateSettings(id: String, settings: QuizSettings) = changeQuiz(id) { it.copy(settings = settings) }

    /** Saves an edited card, or adds it when its id is 0. */
    fun saveCard(quizId: String, card: Card) = changeQuiz(quizId) { quiz ->
        if (card.id == 0L) quiz.addCard(card.a, card.b, card.mediaA, card.mediaB) else quiz.replaceCard(card)
    }

    fun deleteCard(quizId: String, cardId: Long) = changeQuiz(quizId) { it.removeCard(cardId) }

    /** Hearts the quiz, or takes its heart away. */
    fun toggleFavorite(id: String) = changeQuiz(id) { it.copy(favorite = !it.favorite) }

    /** Hearts the group [path], or takes its heart away. */
    fun toggleFavoriteGroup(path: List<String>) {
        if (path.isEmpty()) return
        val old = _state.value.favoriteGroups
        setFavoriteGroups(if (path in old) old.minusElement(path) else old.plusElement(path))
    }

    /** After quizzes were moved or deleted: a group that is gone loses its heart, as a deleted quiz does. */
    private fun dropLostFavorites() {
        val old = _state.value.favoriteGroups
        val left = existingFavorites(_state.value.quizzes, old)
        if (left != old) setFavoriteGroups(left)
    }

    private fun setFavoriteGroups(groups: Set<List<String>>) {
        _state.update { it.copy(favoriteGroups = groups) }
        persist { store.saveFavoriteGroups(groups) }
    }

    /** Notes that a session of the quiz starts now, for the Recently played filter. */
    private fun markPlayed(id: String) = changeQuiz(id) { it.copy(lastPlayed = System.currentTimeMillis()) }

    fun deleteQuiz(id: String, showList: Boolean = true) {
        val quiz = _state.value.quiz(id) ?: return
        _state.update { s ->
            s.copy(quizzes = s.quizzes.without(setOf(id)), screen = if (showList) Screen.QuizList else s.screen)
        }
        dropLostFavorites()
        persist {
            store.deleteQuiz(id)
            store.deleteMedia(quiz.mediaFiles())
        }
    }

    /**
     * Deletes every quiz in the group [path] and in the groups within it, with the
     * pictures and sounds no other quiz uses. The list then shows the nearest group left.
     */
    fun deleteGroup(path: List<String>) {
        if (path.isEmpty()) return
        val (gone, kept) = _state.value.quizzes.partition { it.path.isIn(path) }
        if (gone.isEmpty()) return
        val ids = gone.map { it.id }.toSet()
        _state.update { s -> s.copy(quizzes = s.quizzes.without(ids)) }
        dropLostFavorites()
        val unused = gone.flatMap { it.mediaFiles() }.toSet() - kept.flatMap { it.mediaFiles() }.toSet()
        persist {
            ids.forEach { store.deleteQuiz(it) }
            store.deleteMedia(unused)
        }
    }

    private fun addQuiz(quiz: Quiz) {
        _state.update { s -> s.copy(quizzes = s.quizzes + listOf(quiz)) }
        persist { store.saveQuiz(quiz) }
    }

    private fun changeQuiz(id: String, change: (Quiz) -> Quiz) {
        val old = _state.value.quiz(id) ?: return
        val new = change(old)
        _state.update { s -> s.copy(quizzes = s.quizzes.with(new)) }
        val unused = old.mediaFiles() - new.mediaFiles()
        persist {
            store.saveQuiz(new)
            store.deleteMedia(unused)
        }
    }

    private fun takenNames(): MutableSet<String> = _state.value.quizzes.mapTo(HashSet()) { it.name }

    private fun uniqueName(name: String, taken: Set<String> = takenNames()): String {
        if (name !in taken) return name
        return generateSequence(2) { it + 1 }.map { "$name $it" }.first { it !in taken }
    }

    // Asking

    fun startQuiz(id: String) {
        val quiz = _state.value.quiz(id) ?: return
        val session = when (quiz.settings.mode) {
            QuizMode.Typed -> startSession(quiz)
            QuizMode.Pick -> startPickSession(quiz)
            QuizMode.Speed -> startSpeedRun(quiz)
            QuizMode.Match -> {
                startMatching(quiz)
                return
            }
        }
        if (session == null) {
            message(text(R.string.nothing_due))
            return
        }
        _state.update {
            it.copy(
                session = session,
                screen = Screen.Asking,
                feedback = null,
                revealed = false,
                paused = false,
                after = null,
                seen = emptyList(),
            )
        }
        persist { store.saveSession(session) }
        markPlayed(id)
    }

    fun submit(typed: String, elapsedMillis: Long) = answer { quiz, session ->
        submitAnswer(quiz, session, typed, elapsedMillis)
    }

    /** Pick mode: the choice [picked] (a card) for the card on screen. */
    fun pick(picked: Long, elapsedMillis: Long) = answer { quiz, session ->
        pickAnswer(quiz, session, picked, elapsedMillis)
    }

    private fun answer(check: (Quiz, Session) -> Step) {
        val state = _state.value
        val session = state.session ?: return
        val quiz = state.quiz(session.quizId) ?: return
        val step = check(quiz, session)
        if (step.outcome == Outcome.Ignored) return
        val quizzes = if (step.quiz === quiz) state.quizzes else state.quizzes.with(step.quiz)
        val next = step.session
        val movedOn = next.finished || next.current != session.current || next.round != session.round
        val seen = session.current?.takeIf { movedOn }?.let { state.seen.with(Seen(it, session.direction)) } ?: state.seen
        // Speed mode is about recognizing fast, so it goes straight on.
        val answered = session.current?.takeIf { step.outcome == Outcome.Right && session.speed == null }
        val after = answered?.takeIf { step.quiz.card(it)?.hasAfter() == true }
            ?.let { After(quiz.id, it, session.direction) }
        if (next.finished && next.speed != null) {
            // Speed mode only ends here when its cards are gone.
            _state.value = state.copy(quizzes = quizzes, seen = seen)
            persist { store.saveQuiz(step.quiz) }
            endSpeed()
        } else if (next.finished) {
            val summary = Summary(
                quizId = quiz.id,
                total = next.total,
                firstTry = next.firstTry,
                misses = next.misses,
                rounds = next.round,
                times = next.times,
                confused = step.confused.map { card ->
                    val media = card.answerMedia(next.direction)
                    when {
                        card.answer(next.direction).isNotBlank() -> card.answer(next.direction)
                        isSound(media) -> text(R.string.sound)
                        else -> text(R.string.picture)
                    }
                },
            )
            _state.value = state.copy(
                quizzes = quizzes,
                session = null,
                summary = summary,
                screen = Screen.Done,
                feedback = null,
                revealed = false,
                after = after,
                seen = seen,
            )
            persist {
                store.saveQuiz(step.quiz)
                store.saveSession(null)
            }
        } else {
            val feedback = when (step.outcome) {
                Outcome.Wrong -> Feedback.Wrong
                Outcome.TooSlow -> Feedback.TooSlow
                Outcome.Right, Outcome.Ignored -> null
            }
            _state.value = state.copy(quizzes = quizzes, session = next, feedback = feedback, after = after, seen = seen)
            persist {
                if (step.quiz !== quiz) store.saveQuiz(step.quiz)
                store.saveSession(next)
            }
        }
    }

    fun reveal() {
        val session = _state.value.session ?: return
        val next = revealAnswer(session)
        _state.update { it.copy(session = next, revealed = true, feedback = null) }
        persist { store.saveSession(next) }
    }

    fun hideAnswer() = _state.update { it.copy(revealed = false) }

    /** Shows the hint of the card on screen, which counts as a miss (engine/Session.kt's peek). */
    fun peek() {
        val session = _state.value.session ?: return
        val next = peekCard(session)
        if (next == session) return
        _state.update { it.copy(session = next) }
        persist { store.saveSession(next) }
    }

    /** From the card shown whole after an answer to the next card (or the summary). */
    fun next() = _state.update { it.copy(after = null) }

    /** Stops a timed session's clock and hides its card, by hand or when the app goes away. */
    fun pause() {
        if (_state.value.session?.timed == true) _state.update { it.copy(paused = true) }
    }

    fun resume() = _state.update { it.copy(paused = false) }

    // Speed mode

    /** From the results between levels to the next level. */
    fun continueSpeed() {
        _state.update { it.copy(paused = false) }
        changeSession(::goOn)
    }

    /**
     * Stop in the middle of a level shows that level so far (Done then ends
     * the run); on the results between levels, it ends the run at once.
     */
    fun stopSpeed() {
        val speed = _state.value.session?.speed ?: return
        if (speed.shown != null) endSpeed() else changeSession(::stopLevel)
    }

    /** Ends a speed run. Picks made are already saved, with no confusion penalty for a level left unfinished. */
    fun endSpeed() {
        val quizId = _state.value.session?.quizId ?: return
        _state.update { it.copy(session = null, feedback = null, paused = false, screen = Screen.QuizDetail(quizId)) }
        persist { store.saveSession(null) }
    }

    private fun changeSession(change: (Session) -> Session) {
        val session = _state.value.session ?: return
        val next = change(session)
        _state.update { it.copy(session = next, feedback = null) }
        persist { store.saveSession(next) }
    }

    // Matching

    /** The step a pair on show (UiState.paired) takes once it has been shown. */
    private var shownStep: MatchStep? = null

    /** The last right pair made, for an issue report. */
    private var lastPair: Pair<Long, Long>? = null

    private fun startMatching(quiz: Quiz) {
        shownStep = null
        lastPair = null
        val match = startMatch(quiz)
        if (match == null) {
            message(text(R.string.nothing_due))
            return
        }
        _state.update { it.copy(match = match, mismatch = null, paired = null, screen = Screen.Matching, seen = emptyList()) }
        persist { store.saveMatch(match) }
        markPlayed(quiz.id)
    }

    /**
     * Pairs the side A tile of card [left] with the side B tile of card [right].
     * A right pair whose card shows more once paired stays on show first (see
     * [showedPair]); a pair still on show goes before the new one is made.
     */
    fun pair(left: Long, right: Long) {
        showedPair()
        val before = _state.value
        val match = before.match ?: return
        val quiz = before.quiz(match.quizId) ?: return
        val step = pairTiles(quiz, match, left, right)
        if (step.outcome == PairOutcome.Ignored) return
        val state = if (step.outcome == PairOutcome.Wrong) {
            before
        } else {
            before.copy(seen = listOf(left, right).distinct().fold(before.seen) { seen, id -> seen.with(Seen(id, Direction.AToB)) })
        }
        if (step.outcome != PairOutcome.Wrong) lastPair = left to right
        if (step.outcome != PairOutcome.Wrong && quiz.card(left)?.hasAfter() == true) {
            shownStep = step
            _state.value = state.copy(mismatch = null, paired = left to right)
            return
        }
        takeStep(state, quiz, step, left, right)
    }

    /** Shows the hint of card [id] on its tile on side A ([sideA]) or B; a scored card counts as missed. */
    fun peekTile(id: Long, sideA: Boolean) {
        val match = _state.value.match ?: return
        val next = peekAtTile(match, id, sideA)
        if (next == match) return
        _state.update { it.copy(match = next) }
        persist { store.saveMatch(next) }
    }

    /** Ends the show of the pair just made (MatchScreen, after a moment): its tiles go, and the next block may come. */
    fun showedPair() {
        val step = shownStep ?: return
        shownStep = null
        val state = _state.value
        val (left, right) = state.paired ?: return
        val quiz = state.quiz(state.match?.quizId) ?: return
        takeStep(state.copy(paired = null), quiz, step, left, right)
    }

    private fun takeStep(state: UiState, quiz: Quiz, step: MatchStep, left: Long, right: Long) {
        val quizzes = if (step.quiz === quiz) state.quizzes else state.quizzes.with(step.quiz)
        val next = step.session
        if (next.finished) {
            val summary = Summary(
                quizId = quiz.id,
                total = next.total,
                firstTry = next.firstTry,
                misses = next.misses,
                rounds = next.round,
                times = AnswerTimes(),
                confused = emptyList(),
            )
            _state.value = state.copy(
                quizzes = quizzes,
                match = null,
                mismatch = null,
                summary = summary,
                screen = Screen.Done,
            )
            persist {
                store.saveQuiz(step.quiz)
                store.saveMatch(null)
            }
        } else {
            val mismatch = if (step.outcome == PairOutcome.Wrong) left to right else null
            _state.value = state.copy(quizzes = quizzes, match = next, mismatch = mismatch)
            persist {
                if (step.quiz !== quiz) store.saveQuiz(step.quiz)
                store.saveMatch(next)
            }
        }
    }

    fun clearMismatch() {
        if (_state.value.mismatch != null) _state.update { it.copy(mismatch = null) }
    }

    /**
     * Testing escape hatch (debug builds): ends the session, typed or match,
     * without finishing it. Results recorded so far are kept; no confusion
     * penalty is applied, and a match block in progress is not scored.
     */
    fun abandonSession() {
        shownStep = null
        val state = _state.value
        val quizId = state.session?.quizId ?: state.match?.quizId ?: return
        _state.update {
            it.copy(
                session = null,
                match = null,
                feedback = null,
                revealed = false,
                paused = false,
                mismatch = null,
                after = null,
                paired = null,
                seen = emptyList(),
                screen = Screen.QuizDetail(quizId),
            )
        }
        persist {
            store.saveSession(null)
            store.saveMatch(null)
        }
    }

    /** There is no leaving a session: Back only says how much is left. */
    fun backDuringQuiz() {
        val remaining = _state.value.session?.remaining ?: _state.value.match?.remaining ?: return
        message(plural(R.plurals.finish_first, remaining))
    }

    fun closeSummary() = _state.update { s ->
        val id = s.summary?.quizId
        s.copy(summary = null, screen = if (s.quiz(id) != null) Screen.QuizDetail(id!!) else Screen.QuizList)
    }

    // Sample library

    private val library get() = SampleLibrary(getApplication<Application>().cacheDir)

    fun openSamples() {
        _state.update { it.copy(screen = Screen.Samples) }
        refreshLibrary()
    }

    /**
     * Fetches the catalog from the download site. Offline, shows the catalog as
     * last fetched, or, if there never was one, the samples built into the app.
     */
    fun refreshLibrary() {
        if (_state.value.library.loading) return
        _state.update { it.copy(library = it.library.copy(loading = true)) }
        viewModelScope.launch {
            val (catalog, online) = withContext(Dispatchers.IO) {
                runCatching { library.fetchCatalog() to true }.getOrElse {
                    (library.cachedCatalog() ?: runCatching { builtInCatalog() }.getOrNull()) to false
                }
            }
            _state.update { it.copy(library = it.library.copy(catalog = catalog, online = online, loading = false)) }
        }
    }

    fun addSamples(sources: Collection<String>) = runSamples(sources, update = false)

    fun updateSamples(sources: Collection<String>) = runSamples(sources, update = true)

    /** Removes the quiz added from a sample; it can be added again (without its progress). */
    fun removeSample(source: String) {
        val quiz = _state.value.quizFrom(source) ?: return
        deleteQuiz(quiz.id, showList = false)
        message(text(R.string.sample_removed, quiz.name))
    }

    /** Adds, or with [update] replaces keeping progress, the sample quizzes [sources], a file at a time. */
    private fun runSamples(sources: Collection<String>, update: Boolean) {
        val library = _state.value.library
        val asked = sources.toSet()
        val wanted = library.catalog?.files.orEmpty()
            .map { file -> file to file.quizzes.filter { it.source in asked && it.source !in library.busy } }
            .filter { (_, entries) -> entries.isNotEmpty() }
        if (wanted.isEmpty()) {
            message(text(if (update) R.string.samples_up_to_date else R.string.samples_all_here))
            return
        }
        val waiting = wanted.flatMap { (_, entries) -> entries.map { it.source } }
        _state.update { it.copy(library = it.library.copy(busy = it.library.busy + waiting)) }
        viewModelScope.launch {
            val done = mutableListOf<String>()
            var failed = 0
            for ((file, entries) in wanted) {
                val built = withContext(Dispatchers.IO) { runCatching { buildSamples(file, entries) }.getOrDefault(emptyList()) }
                failed += entries.size - built.size
                // A file's quizzes come to the list together, in one change of it.
                val quizzes = _state.value.quizzes
                val taken = takenNames()
                val added = mutableListOf<Quiz>()
                for (quiz in built) {
                    val existing = quizzes.from(quiz.source!!)
                    if (existing == null) {
                        added += quiz.copy(name = uniqueName(quiz.name, taken)).also { taken += it.name }
                    } else if (update) {
                        changeQuiz(existing.id) { it.replacedBy(quiz) }
                    }
                    if (existing == null || update) done += quiz.name
                }
                _state.update {
                    val busy = it.library.busy - entries.map { entry -> entry.source }.toSet()
                    it.copy(quizzes = if (added.isEmpty()) it.quizzes else it.quizzes + added, library = it.library.copy(busy = busy))
                }
                for (quiz in added) persist { store.saveQuiz(quiz) }
            }
            when {
                failed == 0 -> Unit
                waiting.size == 1 -> message(text(R.string.sample_failed, wanted[0].second[0].name))
                else -> message(plural(R.plurals.samples_failed, failed))
            }
            if (done.isNotEmpty()) tellSamples(done, update)
        }
    }

    /** Samples added, and samples updated, that no message has told of yet. */
    private val untoldAdded = mutableListOf<String>()
    private val untoldUpdated = mutableListOf<String>()

    /**
     * Says which samples were added, or updated ([update]). One message tells of all
     * that were ready while another was on show, so the messages never fall behind.
     */
    private fun tellSamples(names: List<String>, update: Boolean) {
        val untold = if (update) untoldUpdated else untoldAdded
        untold += names
        _messages.trySend {
            val told = untold.toList()
            untold.clear()
            when (told.size) {
                0 -> null
                1 -> text(if (update) R.string.sample_updated_message else R.string.sample_added_message, told[0])
                else -> plural(if (update) R.plurals.samples_updated else R.plurals.samples_added, told.size)
            }
        }
    }

    /**
     * The quizzes [entries] of a sample file: the built-in copy if it matches the catalog,
     * otherwise downloaded. The file is read once for all of them: a workbook has dozens.
     */
    private fun buildSamples(file: SampleFile, entries: List<SampleEntry>): List<Quiz> {
        val builtIn = if (file.builtIn) {
            runCatching { getApplication<Application>().assets.open("$SAMPLES/${file.file}").use { readLimited(it) } }
                .getOrNull()
        } else {
            null
        }
        val bytes = builtIn?.takeIf { sha256(it) == file.sha256 } ?: library.download(file)
        val wanted = entries.map { it.source }.toSet()
        val unzipped = if (isZip(bytes)) unzip(bytes.inputStream()) else emptyMap()
        val quizzes = if (isXlsx(unzipped)) {
            sampleTabs(file.file, unzipped).filter { it.entry.source in wanted }.map { tab ->
                newQuiz(tab.entry.name, tab.cards).copy(text = tab.text, source = tab.entry.source, sourceVersion = tab.entry.version)
            }
        } else {
            // One quiz: the file is its source, and the file's fingerprint its version (see sampleEntries).
            readQuizzes(file.file, bytes).map { it.copy(source = file.file, sourceVersion = file.sha256) }
        }
        // Only a group this version would not give the file by itself is kept with the quiz.
        val group = file.group?.takeIf { it != sampleGroup(file.file) }
        return if (group == null) quizzes else quizzes.map { it.copy(group = group) }
    }

    /** A catalog of just the samples built into the app, for when the site was never reached. */
    private fun builtInCatalog(): SampleCatalog {
        val assets = getApplication<Application>().assets
        val files = assets.list(SAMPLES).orEmpty().associateWith { file ->
            assets.open("$SAMPLES/$file").use { readLimited(it) }
        }
        return buildCatalog(files, files.keys)
    }

    // Files

    /** Imports a .qzx, a .zip with pictures or sounds, or an Excel workbook (one quiz per tab). */
    fun importQuiz(uri: Uri) {
        viewModelScope.launch {
            val quizzes = withContext(Dispatchers.IO) {
                runCatching { readQuizzes(getApplication<Application>().contentResolver, uri) }.getOrNull()
            }.orEmpty().filter { it.cards.isNotEmpty() }
            if (quizzes.isEmpty()) {
                message(text(R.string.import_failed))
                return@launch
            }
            val group = openGroup()
            val taken = takenNames()
            val named = quizzes.map { quiz ->
                quiz.copy(name = uniqueName(quiz.name, taken), group = group).also { taken += it.name }
            }
            _state.update { it.copy(quizzes = it.quizzes + named) }
            for (quiz in named) persist { store.saveQuiz(quiz) }
            if (named.size == 1) {
                openQuiz(named[0].id)
                message(plural(R.plurals.imported, named[0].cards.size))
            } else {
                message(plural(R.plurals.imported_quizzes, named.size))
            }
        }
    }

    fun exportQuiz(id: String, uri: Uri) {
        val quiz = _state.value.quiz(id) ?: return
        viewModelScope.launch {
            val written = withContext(Dispatchers.IO) {
                runCatching {
                    val out = getApplication<Application>().contentResolver.openOutputStream(uri, "w")
                        ?: throw IOException("cannot open $uri")
                    out.use { writeQuiz(quiz, it) }
                }.isSuccess
            }
            message(text(if (written) R.string.exported else R.string.export_failed))
        }
    }

    /** Stores a picture chosen for a card side; [onStored] gets its file name, or null. */
    fun storePicture(uri: Uri, onStored: (String?) -> Unit) =
        storeMedia(uri, R.string.picture_failed, onStored) { storeImage(store.mediaDir, it) }

    /** Stores a sound chosen for a card side; [onStored] gets its file name, or null. */
    fun storeSound(uri: Uri, onStored: (String?) -> Unit) =
        storeMedia(uri, R.string.sound_failed, onStored) { storeSound(store.mediaDir, it) }

    private fun storeMedia(
        uri: Uri,
        @StringRes failed: Int,
        onStored: (String?) -> Unit,
        keep: (ByteArray) -> String?,
    ) {
        viewModelScope.launch {
            val name = withContext(Dispatchers.IO) {
                runCatching {
                    getApplication<Application>().contentResolver.openInputStream(uri)?.use { keep(readLimited(it)) }
                }.getOrNull()
            }
            if (name == null) message(text(failed))
            onStored(name)
        }
    }

    private fun readQuizzes(resolver: ContentResolver, uri: Uri): List<Quiz> {
        val fileName = displayName(resolver, uri) ?: text(R.string.imported_quiz)
        val bytes = resolver.openInputStream(uri)?.use { readLimited(it) } ?: throw IOException("cannot open $uri")
        return readQuizzes(fileName, bytes)
    }

    /**
     * New quizzes from a file: one named after [fileName] from .qzx text or a zip
     * with pictures, sounds or a text, or one per non-empty tab, named after the tab, from an Excel workbook.
     */
    private fun readQuizzes(fileName: String, bytes: ByteArray): List<Quiz> {
        val name = fileName.substringBeforeLast('.').ifBlank { fileName }
        if (!isZip(bytes)) return listOf(newQuiz(name, parseQzx(bytes.toString(Charsets.UTF_8))))
        val entries = unzip(bytes.inputStream())
        if (isXlsx(entries)) {
            return readXlsx(entries)
                .map { newQuiz(it.name, cardsFromSheet(it)).copy(text = textFromSheet(it)) }
                .filter { it.cards.isNotEmpty() }
        }
        val bundle = quizBundle(entries)
        var quiz = newQuiz(name, emptyList()).copy(text = bundle.text)
        // A side "!name" is the zip's picture or sound of that name, stored once however many cards use it.
        val stored = mutableMapOf<String, String?>()
        fun media(entry: String?): String? {
            val data = bundle.files[entry ?: return null] ?: return null
            return stored.getOrPut(entry) {
                when (mediaKind(entry)) {
                    MediaKind.Picture -> storeImage(store.mediaDir, data)
                    MediaKind.Sound -> storeSound(store.mediaDir, data)
                    null -> null
                }
            }
        }
        for (card in parseQzx(bundle.qzx)) {
            val a = parseSide(card.a, bundle.files.keys)
            val b = parseSide(card.b, bundle.files.keys)
            val hint = a.hint ?: b.hint ?: ""
            quiz = quiz.addCard(a.text, b.text, media(a.file), media(b.file), media(a.sound), media(b.sound), hint)
        }
        return listOf(quiz)
    }

    private fun newQuiz(name: String, cards: List<QzxCard>) =
        cards.fold(Quiz(UUID.randomUUID().toString(), name)) { quiz, card -> quiz.addCard(card.a, card.b) }

    /**
     * Plain .qzx when the quiz has no pictures, sounds, hints or text; otherwise a
     * zip with them, each card's hint ending its side A (see [exportsAsZip]).
     */
    private fun writeQuiz(quiz: Quiz, out: OutputStream) {
        fun side(text: String, media: String?, sound: String?, hint: String? = null) =
            formatSide(QzxSide(text, media, sound, hint))
        val qzx = formatQzx(
            quiz.cards.map { QzxCard(side(it.a, it.mediaA, it.soundA, it.hint), side(it.b, it.mediaB, it.soundB)) },
        )
        if (exportsAsZip(quiz)) {
            val files = quiz.mediaFiles().associateWith { store.mediaFile(it) }
            writeZip(out, quiz.name.replace(Regex("[/\\\\]"), "_"), qzx, files, quiz.text)
        } else {
            out.write(qzx.toByteArray(Charsets.UTF_8))
        }
    }

    // Issue reports

    /** Reports not sent yet, oldest first; also on disk until sent. Only touched on the main thread. */
    private var outbox: List<Report> = emptyList()
    /** How many of them, the first ones, had to wait: when those go, a message says so. */
    private var late = 0
    private var sending = false
    /** Say how the report just made went, once its sending is over. */
    private var announce = false
    /** The next try for reports that are waiting. */
    private var retry: Job? = null

    /**
     * Reports [problem] (and [note]) with what is on screen: the card shown
     * after an answer; in Match the tiles, [pickedLeft] and [pickedRight] first,
     * and the last pair made; otherwise the card asked and its choices,
     * [marked] (the sound choice played last) noted; looking back, the card
     * [looked] at. It goes in the background and waits on the phone until it can.
     */
    fun report(
        problem: ReportProblem,
        note: String,
        marked: Long? = null,
        pickedLeft: Long? = null,
        pickedRight: Long? = null,
        looked: Seen? = null,
    ) {
        val state = _state.value
        val after = state.after
        val session = state.session
        val match = state.match
        val about: Triple<Quiz, String, String> = when {
            looked != null -> {
                val quiz = state.quiz(session?.quizId ?: match?.quizId) ?: return
                val card = quiz.card(looked.cardId) ?: return
                Triple(quiz, reportMode(quiz.settings.mode, looked.direction, lookingBack = true), reportCards(card))
            }
            after != null -> {
                val quiz = state.quiz(after.quizId) ?: return
                val card = quiz.card(after.cardId) ?: return
                Triple(quiz, reportMode(quiz.settings.mode, after.direction), reportCards(card))
            }
            state.screen == Screen.Matching && match != null -> {
                val quiz = state.quiz(match.quizId) ?: return
                Triple(quiz, reportMode(match), reportCards(quiz, match, pickedLeft, pickedRight, lastPair))
            }
            session != null -> {
                val quiz = state.quiz(session.quizId) ?: return
                Triple(quiz, reportMode(session), reportCards(quiz, session, marked))
            }
            else -> return
        }
        val (quiz, mode, cards) = about
        queueReport(problem, note, reportQuiz(quiz), mode, cards)
    }

    /**
     * Reports [problem] (and [note]) on [screen], a screen with no cards on it,
     * with the quiz [quizId] if one is open there.
     */
    fun reportScreen(screen: ReportScreen, quizId: String?, problem: ReportProblem, note: String) {
        val quiz = _state.value.quiz(quizId)
        queueReport(problem, note, quiz?.let(::reportQuiz) ?: REPORT_NONE, screen.form, REPORT_NONE)
    }

    /** Puts a report in the outbox, on disk too, and sends what waits there. */
    private fun queueReport(problem: ReportProblem, note: String, quiz: String, mode: String, cards: String) {
        val report = Report(
            problem = problem.form,
            note = note.trim(),
            quiz = quiz,
            mode = mode,
            cards = cards,
            app = "Quiz ${BuildConfig.VERSION_NAME} (${BuildConfig.VERSION_CODE})",
            device = deviceDescription(),
        )
        outbox = outbox + report
        val waiting = outbox
        persist { store.saveReports(waiting) }
        announce = true
        sendReports()
    }

    /** The network reaches the internet again (MainActivity): reports that are waiting go now. */
    fun online() = sendReports()

    /**
     * Sends the outbox, oldest first, stopping at the first that fails; what is
     * left goes with the next report, when the network is back ([online]), when
     * the app starts, or in [REPORT_RETRY_MILLIS], whichever comes first. Reports
     * that had to wait are told of when they go, on whichever screen that is (eb's
     * report of 2026-12-26).
     */
    private fun sendReports() {
        if (sending || outbox.isEmpty()) return
        retry?.cancel()
        retry = null
        sending = true
        val batch = outbox
        viewModelScope.launch {
            val sent = withContext(Dispatchers.IO) {
                val target = parseFormLink(ReportForm.link) ?: return@withContext 0
                batch.takeWhile { sendReport(target, it) }.size
            }
            sending = false
            // Reports made meanwhile were added after the batch.
            outbox = outbox.drop(sent)
            val waiting = outbox
            persist { store.saveReports(waiting) }
            val sentLate = minOf(sent, late)
            if (sentLate > 0) message(plural(R.plurals.reports_sent_late, sentLate))
            late = if (sent == batch.size) 0 else waiting.size
            if (sent == batch.size && waiting.isNotEmpty()) {
                sendReports()
                return@launch
            }
            if (announce) {
                announce = false
                message(text(if (waiting.isEmpty()) R.string.report_sent else R.string.report_saved))
            }
            if (waiting.isNotEmpty()) {
                retry = viewModelScope.launch {
                    delay(REPORT_RETRY_MILLIS)
                    sendReports()
                }
            }
        }
    }

    private fun displayName(resolver: ContentResolver, uri: Uri): String? =
        resolver.query(uri, arrayOf(OpenableColumns.DISPLAY_NAME), null, null, null)?.use { cursor ->
            if (cursor.moveToFirst()) cursor.getString(0) else null
        }

    private fun persist(write: () -> Unit) {
        diskThread.execute {
            try {
                write()
            } catch (e: IOException) {
                message(text(R.string.save_failed))
            }
        }
    }

    private fun message(text: String) {
        _messages.trySend { text }
    }

    /** A card sound could not be played (its file is missing, or Android can't play its format). */
    fun soundFailed() = message(text(R.string.play_failed))

    // Messages in the language chosen in the app, which the Application itself does not follow.
    private fun text(@StringRes id: Int, vararg args: Any) =
        inAppLanguage(getApplication<Application>()).getString(id, *args)

    private fun plural(@PluralsRes id: Int, count: Int) =
        inAppLanguage(getApplication<Application>()).resources.getQuantityString(id, count, count)

    // Last in the class: it starts at once and, when the disk answers fast enough, gets
    // past its waits before the constructor is done, so everything must be set up by then.
    init {
        viewModelScope.launch { load() }
    }
}

/** This list with [seen] last, keeping the last [LOOK_BACK]. */
private fun List<Seen>.with(seen: Seen) = (this + seen).takeLast(LOOK_BACK)
