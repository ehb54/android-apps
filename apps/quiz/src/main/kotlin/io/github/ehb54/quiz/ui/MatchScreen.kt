package io.github.ehb54.quiz.ui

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
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.text.TextAutoSize
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.SnackbarHost
import androidx.compose.material3.SnackbarHostState
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.em
import androidx.compose.ui.unit.sp
import io.github.ehb54.quiz.R
import io.github.ehb54.quiz.engine.MatchSession
import io.github.ehb54.quiz.model.Card
import io.github.ehb54.quiz.model.Quiz
import io.github.ehb54.quiz.model.isSound
import kotlinx.coroutines.delay
import java.io.File

private val TEXT_TILE = 80.dp
private val PICTURE_TILE = 112.dp
private val SCREEN_PADDING = 16.dp
private val COLUMN_SPACING = 12.dp
private val TILE_SPACING = 8.dp

/** The line at the top, with Peek beside it, and the space under it. */
private val TOP_LINE = 40.dp
private val TOP_SPACING = 12.dp

/** How far long text shrinks to fit the screen, and to fit the moment a pair just made is shown. */
private val SMALLEST_TEXT = 11.sp
private val SMALLEST_SHOWN = 8.sp

/** How long a pair just made shows what its card shows once paired, before its tiles go. */
private const val PAIR_SHOWN_MS = 500L

/**
 * A block of tiles in two columns, side A on the left and side B on the right,
 * each shuffled: tap one on each side to pair them. Paired tiles leave a gap,
 * so the others stay put; a wrong pair is marked until the next tap. When the
 * block is cleared the next one appears. A sound tile plays when tapped, and is
 * picked; tapped again once picked, it plays again, and a third tap lets it go
 * (any other picked tile is let go by a second tap). A right pair whose
 * card shows more once paired (a file's text, a sound) shows it on its tiles
 * for a moment before they go, and plays the sound when the quiz's "Play the
 * sound after the answer" is on. In a quiz with hints, Peek beside the line
 * at the top shows the picked tile's hint on it, and its card counts as
 * missed. The flag in the top bar reports an issue with the tiles on screen,
 * a picked one first; Look back shows the cards paired so far ([seen]). Back does not leave.
 * No tile cuts its text off: see [fitTiles].
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun MatchScreen(
    quiz: Quiz,
    session: MatchSession,
    mismatch: Pair<Long, Long>?,
    paired: Pair<Long, Long>?,
    seen: List<Seen>,
    mediaDir: File,
    snackbar: SnackbarHostState,
    vm: QuizViewModel,
) {
    BackHandler(onBack = vm::backDuringQuiz)
    val player = LocalSoundPlayer.current
    if (paired != null) {
        val (left, right) = paired
        val card = quiz.card(left)
        val sound = card?.sound(sideA = true) ?: card?.sound(sideA = false)
        if (sound != null && quiz.settings.soundAfter) PlayOnce("$left:$right", File(mediaDir, sound))
        LaunchedEffect(paired) {
            delay(PAIR_SHOWN_MS)
            vm.showedPair()
        }
    }
    // A half-made pair belongs to its block.
    var pickedLeft by rememberSaveable(session.round, session.left) { mutableStateOf<Long?>(null) }
    var pickedRight by rememberSaveable(session.round, session.left) { mutableStateOf<Long?>(null) }
    fun pick(left: Long?, right: Long?) {
        vm.clearMismatch()
        val l = left ?: pickedLeft
        val r = right ?: pickedRight
        if (l != null && r != null) {
            pickedLeft = null
            pickedRight = null
            vm.pair(l, r)
        } else {
            pickedLeft = l
            pickedRight = r
        }
    }
    var reporting by rememberSaveable { mutableStateOf(false) }
    if (reporting) {
        ReportDialog(R.string.report_about_tiles, quiz.cards.any { it.hint.isNotBlank() }, { reporting = false }) { problem, note ->
            reporting = false
            vm.report(problem, note, pickedLeft = pickedLeft, pickedRight = pickedRight)
        }
    }
    var lookingBack by rememberSaveable { mutableStateOf(false) }
    if (lookingBack) {
        LookBack(quiz, seen, mediaDir, { looked, problem, note -> vm.report(problem, note, looked = looked) }) {
            lookingBack = false
        }
    }
    var titled by rememberSaveable { mutableStateOf(false) }
    // The picked sound tile has been played again, so the next tap lets it go.
    var replayed by rememberSaveable(session.round, session.left) { mutableStateOf(false) }
    fun tap(id: Long, sideA: Boolean) {
        val card = quiz.card(id) ?: return
        val sound = (if (sideA) card.mediaA else card.mediaB)?.takeIf(::isSound)?.let { File(mediaDir, it) }
        val picked = if (sideA) pickedLeft else pickedRight
        when {
            id != picked -> {
                replayed = false
                if (sound != null) player.play(sound)
                if (sideA) pick(id, null) else pick(null, id)
            }
            // A picked sound tile plays again once, then is let go; any other picked tile is let go at once.
            sound != null && !replayed -> {
                replayed = true
                player.play(sound)
            }
            else -> {
                replayed = false
                if (sound != null && player.playing == sound) player.stop()
                if (sideA) pickedLeft = null else pickedRight = null
            }
        }
    }

    Scaffold(
        topBar = {
            Column {
                TopAppBar(
                    title = { QuizTitle(quiz, titled) { titled = it } },
                    actions = {
                        LookBackButton(seen) { lookingBack = true }
                        ReportButton { reporting = true }
                        RoundCounter(session.round, session.remaining, vm::abandonSession)
                        OverflowMenu(fullTitleEntry { titled = it })
                    },
                )
                SessionProgress(session.cleared, session.total)
            }
        },
        snackbarHost = { SnackbarHost(snackbar) },
    ) { insets ->
        BoxWithConstraints(
            Modifier
                .fillMaxSize()
                .padding(insets),
        ) {
            val fit = fitTiles(
                rows = List(maxOf(session.left.size, session.right.size)) { row ->
                    listOfNotNull(
                        session.left.getOrNull(row)?.let { quiz.words(it, sideA = true, session.peekedLeft) },
                        session.right.getOrNull(row)?.let { quiz.words(it, sideA = false, session.peekedRight) },
                    )
                },
                width = (maxWidth - SCREEN_PADDING * 2 - COLUMN_SPACING) / 2,
                minHeight = maxOf(quiz.tileHeight(session.left, sideA = true), quiz.tileHeight(session.right, sideA = false)),
                spacing = TILE_SPACING,
                room = maxHeight - SCREEN_PADDING * 2 - TOP_LINE - TOP_SPACING,
                style = MaterialTheme.typography.bodyMedium,
                smallest = SMALLEST_TEXT,
            )
            Column(
                Modifier
                    .fillMaxSize()
                    .padding(SCREEN_PADDING)
                    .verticalScroll(rememberScrollState()),
                verticalArrangement = Arrangement.spacedBy(TOP_SPACING),
            ) {
                Row(Modifier.heightIn(min = TOP_LINE), verticalAlignment = Alignment.CenterVertically) {
                    Text(
                        stringResource(if (mismatch != null) R.string.not_a_pair else R.string.match_hint),
                        modifier = Modifier.weight(1f),
                        color = if (mismatch != null) MaterialTheme.colorScheme.error else Color.Unspecified,
                        style = MaterialTheme.typography.bodyMedium,
                    )
                    if (quiz.cards.any { it.hint.isNotBlank() }) {
                        // The picked tile, if its card has a hint not yet on show.
                        val left = pickedLeft?.takeIf { it !in session.peekedLeft }
                        val right = pickedRight?.takeIf { it !in session.peekedRight }
                        val target = (left?.let { it to true } ?: right?.let { it to false })
                            ?.takeIf { (id, _) -> quiz.card(id)?.hint?.isNotBlank() == true }
                        PeekButton(enabled = target != null) { target?.let { (id, sideA) -> vm.peekTile(id, sideA) } }
                    }
                }
                Row(horizontalArrangement = Arrangement.spacedBy(COLUMN_SPACING)) {
                    TileColumn(
                        tiles = session.left,
                        matched = session.matchedLeft,
                        peeked = session.peekedLeft,
                        picked = pickedLeft,
                        wrong = mismatch?.first,
                        shown = paired?.first,
                        quiz = quiz,
                        sideA = true,
                        fit = fit,
                        mediaDir = mediaDir,
                        onTap = { id -> tap(id, sideA = true) },
                        modifier = Modifier.weight(1f),
                    )
                    TileColumn(
                        tiles = session.right,
                        matched = session.matchedRight,
                        peeked = session.peekedRight,
                        picked = pickedRight,
                        wrong = mismatch?.second,
                        shown = paired?.second,
                        quiz = quiz,
                        sideA = false,
                        fit = fit,
                        mediaDir = mediaDir,
                        onTap = { id -> tap(id, sideA = false) },
                        modifier = Modifier.weight(1f),
                    )
                }
            }
        }
    }
}

private fun Card.media(sideA: Boolean) = if (sideA) mediaA else mediaB

/** What card [id]'s tile shows as text, its hint too if it is [peeked] at. */
private fun Quiz.words(id: Long, sideA: Boolean, peeked: Set<Long>): TileWords? = card(id)?.let { card ->
    TileWords(
        text = if (sideA) card.a else card.b,
        media = card.media(sideA) != null,
        hint = if (id in peeked) card.hint else "",
    )
}

/** How tall a column's [tiles] are at least: more when it has pictures. */
private fun Quiz.tileHeight(tiles: List<Long>, sideA: Boolean): Dp {
    val pictures = tiles.any { id -> card(id)?.media(sideA)?.let { !isSound(it) } == true }
    return if (pictures) PICTURE_TILE else TEXT_TILE
}

@Composable
private fun TileColumn(
    tiles: List<Long>,
    matched: Set<Long>,
    peeked: Set<Long>,
    picked: Long?,
    wrong: Long?,
    shown: Long?,
    quiz: Quiz,
    sideA: Boolean,
    fit: TileFit,
    mediaDir: File,
    onTap: (Long) -> Unit,
    modifier: Modifier = Modifier,
) {
    val minHeight = quiz.tileHeight(tiles, sideA)
    Column(modifier, verticalArrangement = Arrangement.spacedBy(TILE_SPACING)) {
        tiles.forEachIndexed { index, id ->
            val card = quiz.card(id)
            val height = maxOf(minHeight, fit.heights[index])
            if (card == null || id in matched) {
                Spacer(
                    Modifier
                        .fillMaxWidth()
                        .height(height),
                )
            } else {
                Tile(
                    card = card,
                    sideA = sideA,
                    mediaDir = mediaDir,
                    number = index + 1,
                    selected = id == picked,
                    wrong = id == wrong,
                    shown = id == shown,
                    peeked = id in peeked,
                    fit = fit,
                    height = height,
                    modifier = Modifier.testTag(tileTag(id, sideA)),
                ) { onTap(id) }
            }
        }
    }
}

/**
 * One side of [card] as a tile; [shown], with what it shows once paired (a
 * file's text, a sound's sign); [peeked], with the card's hint under it.
 */
@Composable
private fun Tile(
    card: Card,
    sideA: Boolean,
    mediaDir: File,
    number: Int,
    selected: Boolean,
    wrong: Boolean,
    shown: Boolean,
    peeked: Boolean,
    fit: TileFit,
    height: Dp,
    modifier: Modifier = Modifier,
    onClick: () -> Unit,
) {
    val colors = MaterialTheme.colorScheme
    val text = if (sideA) card.a else card.b
    val media = card.media(sideA)
    val marked = selected || shown
    Surface(
        modifier = modifier
            .fillMaxWidth()
            .height(height)
            .selectable(selected = marked, enabled = !shown, role = Role.Button, onClick = onClick),
        shape = MaterialTheme.shapes.medium,
        color = when {
            wrong -> colors.errorContainer
            marked -> colors.primaryContainer
            else -> colors.surfaceVariant
        },
        border = BorderStroke(
            if (marked || wrong) 2.dp else 1.dp,
            when {
                wrong -> colors.error
                marked -> colors.primary
                else -> colors.outlineVariant
            },
        ),
    ) {
        Column(Modifier.padding(TILE_PADDING), horizontalAlignment = Alignment.CenterHorizontally) {
            Box(
                Modifier
                    .fillMaxWidth()
                    .weight(1f),
                contentAlignment = Alignment.Center,
            ) {
                when {
                    shown -> ShownSide(card, sideA, mediaDir, number, fit.style)
                    media != null && isSound(media) -> SoundTileContent(File(mediaDir, media), number, button = false)
                    media != null -> CardImage(File(mediaDir, media), Modifier.fillMaxSize(), maxSide = 512)
                    else -> Text(text, style = fit.style, textAlign = TextAlign.Center)
                }
            }
            if (peeked && card.hint.isNotBlank()) PeekedHint(card.hint, tileStyle = fit.hintStyle)
        }
    }
}

/**
 * A side of a pair just made, whole: its picture, then its sound's sign and
 * its text. The tile keeps its height for that moment, so text that does not
 * fit beside the rest shrinks.
 */
@Composable
private fun ShownSide(card: Card, sideA: Boolean, mediaDir: File, number: Int, style: TextStyle) {
    val text = if (sideA) card.a else card.b
    val media = card.media(sideA)
    val picture = media != null && !isSound(media)
    val sound = card.sound(sideA)
    Column(
        Modifier.fillMaxSize(),
        verticalArrangement = Arrangement.Center,
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        if (media != null && picture) {
            CardImage(
                File(mediaDir, media),
                Modifier
                    .fillMaxWidth()
                    .weight(1f),
                maxSide = 512,
            )
        }
        Row(verticalAlignment = Alignment.CenterVertically) {
            if (sound != null) SoundIcon(File(mediaDir, sound))
            when {
                text.isNotBlank() -> Text(
                    text,
                    autoSize = TextAutoSize.StepBased(minFontSize = SMALLEST_SHOWN, maxFontSize = style.fontSize, stepSize = 1.sp),
                    style = style.copy(lineHeight = (style.lineHeight.value / style.fontSize.value).em),
                    textAlign = TextAlign.Center,
                    // Under a picture, no more than three lines of it.
                    maxLines = if (picture) 3 else Int.MAX_VALUE,
                )
                media != null && isSound(media) ->
                    Text(stringResource(R.string.sound_number, number), style = MaterialTheme.typography.titleMedium)
            }
        }
    }
}
