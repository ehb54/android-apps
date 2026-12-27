package io.github.ehb54.quiz.ui

import android.os.SystemClock
import androidx.activity.compose.BackHandler
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.SnackbarHost
import androidx.compose.material3.SnackbarHostState
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import io.github.ehb54.quiz.R
import io.github.ehb54.quiz.engine.Session
import io.github.ehb54.quiz.engine.Stopwatch
import io.github.ehb54.quiz.model.Quiz
import io.github.ehb54.quiz.model.isSound
import java.io.File

/** More choices than this, all pictures or sounds, are tiled two to a row. */
private const val TILE_ABOVE = 4

private val TEXT_CHOICE = 64.dp
private val PICTURE_CHOICE = 120.dp
private val CHOICE_SPACING = 12.dp

/** How far long text shrinks to fit a choice, before the choice grows. */
private val SMALLEST_TEXT = 14.sp

/** A hint leaves room beside it for the line above the choices. */
private val HINT_WIDTH = 220.dp

/**
 * Pick mode: one card's prompt (text, picture or sound) and a few choices from
 * the other side. A wrong choice is marked and can't be picked again; the card
 * stays until the right one is picked. A sound choice takes two taps: the
 * first plays it and marks it, a second on the marked one picks it, so each
 * can be heard first. A card with a hint has Peek beside the
 * line above the choices, which shows it and counts as a miss (not in speed
 * mode). The flag in the top bar reports an issue with the card or its
 * choices, and Look back shows the cards gone by ([seen]); the clock stops
 * meanwhile. Back does not leave, except in speed
 * mode, which goes on until stopped: there Back asks whether to stop. No
 * choice cuts its text off: see [fitTiles].
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun PickScreen(
    quiz: Quiz,
    session: Session,
    feedback: Feedback?,
    paused: Boolean,
    seen: List<Seen>,
    mediaDir: File,
    snackbar: SnackbarHostState,
    vm: QuizViewModel,
) {
    val speed = session.speed
    var confirmStop by rememberSaveable { mutableStateOf(false) }
    BackHandler { if (speed != null) confirmStop = true else vm.backDuringQuiz() }
    if (confirmStop) {
        AlertDialog(
            onDismissRequest = { confirmStop = false },
            title = { Text(stringResource(R.string.stop_title)) },
            text = { Text(stringResource(R.string.stop_text, speed?.level ?: 1)) },
            confirmButton = {
                TextButton(onClick = {
                    confirmStop = false
                    vm.stopSpeed()
                }) { Text(stringResource(R.string.stop)) }
            },
            dismissButton = { TextButton(onClick = { confirmStop = false }) { Text(stringResource(R.string.keep_going)) } },
        )
    }
    var reporting by rememberSaveable { mutableStateOf(false) }
    var lookingBack by rememberSaveable { mutableStateOf(false) }
    var about by rememberSaveable { mutableStateOf(false) }
    var titled by rememberSaveable { mutableStateOf(false) }
    val card = session.current?.let(quiz::card) ?: return
    val direction = session.direction
    // The clock starts when the card shows, or when its sound has played, and stops
    // while paused (or while asked whether to stop, reporting, looking back, or showing About or the full title).
    val clockStopped = paused || confirmStop || reporting || lookingBack || about || titled
    val clock = remember(session.round, card.id, session.missesOnCurrent) {
        Stopwatch(SystemClock::elapsedRealtime, running = !clockStopped)
    }
    LaunchedEffect(clock, clockStopped) { clock.running = !clockStopped }
    if (session.timed) WhenAway(vm::pause)
    val player = LocalSoundPlayer.current
    LaunchedEffect(paused) { if (paused) player.stop() }
    val colors = MaterialTheme.colorScheme
    // The sound choice last played, which a second tap picks; none after a wrong pick.
    var heard by rememberSaveable(session.round, card.id, session.missesOnCurrent) { mutableStateOf<Long?>(null) }
    if (reporting) {
        ReportDialog(R.string.report_about_choices, quiz.cards.any { it.hint.isNotBlank() }, { reporting = false }) { problem, note ->
            reporting = false
            vm.report(problem, note, marked = heard)
        }
    }
    if (lookingBack) {
        LookBack(quiz, seen, mediaDir, { looked, problem, note -> vm.report(problem, note, looked = looked) }) {
            lookingBack = false
        }
    }

    Scaffold(
        topBar = {
            Column {
                TopAppBar(
                    title = { QuizTitle(quiz, titled) { titled = it } },
                    actions = {
                        if (!paused) {
                            LookBackButton(seen) { lookingBack = true }
                            ReportButton { reporting = true }
                        }
                        RoundCounter(session.round, session.remaining, vm::abandonSession, level = speed?.level)
                        if (session.timed && !paused) PauseButton(vm::pause)
                        if (speed != null) TextButton(onClick = vm::stopSpeed) { Text(stringResource(R.string.stop)) }
                        OverflowMenu(fullTitleEntry { titled = it }, onAbout = { about = it })
                    },
                )
                SessionProgress(session.cleared, session.total)
            }
        },
        snackbarHost = { SnackbarHost(snackbar) },
    ) { insets ->
        if (paused) {
            PausedPane(vm::resume, Modifier.padding(insets))
        } else {
            Column(
                Modifier
                    .fillMaxSize()
                    .padding(insets)
                    .padding(24.dp)
                    .verticalScroll(rememberScrollState()),
                verticalArrangement = Arrangement.spacedBy(12.dp),
            ) {
                Prompt(card, direction, mediaDir, pictureHeight = 280.dp, playKey = listOf(session.round, card.id)) {
                    clock.restart()
                }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text(
                        stringResource(
                            when (feedback) {
                                Feedback.Wrong -> R.string.not_that_one
                                Feedback.TooSlow -> R.string.too_slow
                                null -> R.string.pick_hint
                            },
                        ),
                        modifier = Modifier.weight(1f),
                        color = if (feedback != null) colors.error else colors.onSurfaceVariant,
                        style = MaterialTheme.typography.bodyMedium,
                    )
                    if (speed == null) {
                        Peek(card.hint, session.peeked, vm::peek, Modifier.padding(start = 8.dp).widthIn(max = HINT_WIDTH))
                    }
                }
                val choices = session.choices.mapNotNull(quiz::card)
                // Many pictures or sounds sit two to a row; text keeps the whole width.
                val columns = if (choices.size > TILE_ABOVE && choices.all { it.answerMedia(direction) != null }) 2 else 1
                BoxWithConstraints {
                    // The prompt above takes what it takes, so long text shrinks a little, then its choice grows.
                    val rows = choices.chunked(columns)
                    val fit = fitTiles(
                        rows = rows.map { cells -> cells.map { TileWords(it.answer(direction), it.answerMedia(direction) != null) } },
                        width = (maxWidth - CHOICE_SPACING * (columns - 1)) / columns,
                        minHeight = TEXT_CHOICE,
                        spacing = CHOICE_SPACING,
                        room = 0.dp,
                        style = MaterialTheme.typography.titleMedium,
                        smallest = SMALLEST_TEXT,
                    )
                    Column(verticalArrangement = Arrangement.spacedBy(CHOICE_SPACING)) {
                        rows.forEachIndexed { row, cells ->
                            Row(horizontalArrangement = Arrangement.spacedBy(CHOICE_SPACING)) {
                                cells.forEachIndexed { column, choice ->
                                    val media = choice.answerMedia(direction)
                                    Choice(
                                        text = choice.answer(direction),
                                        media = media,
                                        mediaDir = mediaDir,
                                        number = row * columns + column + 1,
                                        ruledOut = choice.id in session.ruledOut,
                                        marked = choice.id == heard,
                                        height = maxOf(if (media != null && !isSound(media)) PICTURE_CHOICE else TEXT_CHOICE, fit.heights[row]),
                                        style = fit.style,
                                        modifier = Modifier.weight(1f).testTag(choiceTag(choice.id)),
                                    ) {
                                        if (media != null && isSound(media) && choice.id != heard) {
                                            heard = choice.id
                                            player.play(File(mediaDir, media))
                                        } else {
                                            vm.pick(choice.id, clock.millis)
                                        }
                                    }
                                }
                                repeat(columns - cells.size) { Spacer(Modifier.weight(1f)) }
                            }
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun Choice(
    text: String,
    media: String?,
    mediaDir: File,
    number: Int,
    ruledOut: Boolean,
    marked: Boolean,
    height: Dp,
    style: TextStyle,
    modifier: Modifier = Modifier,
    onTap: () -> Unit,
) {
    val colors = MaterialTheme.colorScheme
    Surface(
        modifier = modifier
            .fillMaxWidth()
            .height(height)
            .alpha(if (ruledOut) 0.6f else 1f)
            .selectable(selected = marked, enabled = !ruledOut, role = Role.Button, onClick = onTap),
        shape = MaterialTheme.shapes.medium,
        color = when {
            ruledOut -> colors.errorContainer
            marked -> colors.primaryContainer
            else -> colors.surfaceVariant
        },
        border = BorderStroke(
            if (marked) 2.dp else 1.dp,
            when {
                ruledOut -> colors.error
                marked -> colors.primary
                else -> colors.outlineVariant
            },
        ),
    ) {
        Box(Modifier.padding(TILE_PADDING), contentAlignment = Alignment.Center) {
            if (media != null && isSound(media)) {
                // The whole choice plays (first tap) and picks (second): no button of its own.
                SoundTileContent(File(mediaDir, media), number, button = false)
            } else if (media != null) {
                CardImage(File(mediaDir, media), Modifier.fillMaxSize(), maxSide = 512)
            } else {
                Text(text, style = style, textAlign = TextAlign.Center)
            }
        }
    }
}
