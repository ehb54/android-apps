package io.github.ehb54.quiz.ui

import androidx.annotation.StringRes
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.widthIn
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.FilledTonalIconButton
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.produceState
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import io.github.ehb54.core.ui.BuildInfo
import io.github.ehb54.core.ui.BuildInfoCard
import io.github.ehb54.quiz.R
import io.github.ehb54.quiz.data.loadImage
import io.github.ehb54.quiz.model.Card
import io.github.ehb54.quiz.model.Direction
import io.github.ehb54.quiz.model.Progress
import io.github.ehb54.quiz.model.QuizMode
import io.github.ehb54.quiz.model.isSound
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.withContext
import java.io.File
import io.github.ehb54.core.ui.R as CoreR

/** Which build this is, for About; [QuizApp] provides it. */
val LocalBuildInfo = staticCompositionLocalOf<BuildInfo?> { null }

/**
 * The ⋮ button in a top bar, on every screen, with its menu of (label, action)
 * [entries] and, last, About. [onAbout] hears when About opens and closes, so a
 * timed card's clock can stop meanwhile.
 */
@Composable
fun OverflowMenu(entries: List<Pair<Int, () -> Unit>> = emptyList(), onAbout: (Boolean) -> Unit = {}) {
    var open by remember { mutableStateOf(false) }
    var about by rememberSaveable { mutableStateOf(false) }
    fun showAbout(shown: Boolean) {
        about = shown
        onAbout(shown)
    }
    Box {
        IconButton(onClick = { open = true }) {
            Icon(painterResource(CoreR.drawable.core_ui_ic_more), stringResource(R.string.more))
        }
        DropdownMenu(expanded = open, onDismissRequest = { open = false }) {
            (entries + (R.string.about to { showAbout(true) })).forEach { (label, action) ->
                DropdownMenuItem(
                    text = { Text(stringResource(label)) },
                    onClick = {
                        open = false
                        action()
                    },
                )
            }
        }
    }
    if (about) {
        AlertDialog(
            onDismissRequest = { showAbout(false) },
            title = { Text(stringResource(R.string.about)) },
            text = { LocalBuildInfo.current?.let { BuildInfoCard(it) } },
            confirmButton = { TextButton(onClick = { showAbout(false) }) { Text(stringResource(R.string.ok)) } },
        )
    }
}

@Composable
fun NameDialog(
    @StringRes title: Int,
    initial: String,
    onDismiss: () -> Unit,
    onConfirm: (String) -> Unit,
) {
    var name by rememberSaveable { mutableStateOf(initial) }
    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text(stringResource(title)) },
        text = {
            OutlinedTextField(
                value = name,
                onValueChange = { name = it },
                label = { Text(stringResource(R.string.quiz_name)) },
                singleLine = true,
            )
        },
        confirmButton = {
            TextButton(onClick = { onConfirm(name) }, enabled = name.isNotBlank()) { Text(stringResource(R.string.ok)) }
        },
        dismissButton = { TextButton(onClick = onDismiss) { Text(stringResource(R.string.cancel)) } },
    )
}

@Composable
fun ConfirmDialog(
    text: String,
    @StringRes confirm: Int,
    onDismiss: () -> Unit,
    onConfirm: () -> Unit,
) {
    AlertDialog(
        onDismissRequest = onDismiss,
        text = { Text(text) },
        confirmButton = { TextButton(onClick = onConfirm) { Text(stringResource(confirm)) } },
        dismissButton = { TextButton(onClick = onDismiss) { Text(stringResource(R.string.cancel)) } },
    )
}

/** A label with − and + buttons stepping through [values]. */
@Composable
fun Stepper(
    label: String,
    value: Int,
    values: List<Int>,
    valueText: String,
    onChange: (Int) -> Unit,
) {
    val index = values.indexOf(value).let { if (it < 0) values.indexOfLast { v -> v < value } else it }
    Row(verticalAlignment = Alignment.CenterVertically) {
        Text(label, Modifier.weight(1f))
        TextButton(onClick = { onChange(values[index - 1]) }, enabled = index > 0) { Text("−") }
        Text(valueText, Modifier.widthIn(min = 48.dp), textAlign = TextAlign.Center)
        TextButton(onClick = { onChange(values[index + 1]) }, enabled = index < values.lastIndex) { Text("+") }
    }
}

/** A card picture, decoded off the main thread at no more than [maxSide] pixels. */
@Composable
fun CardImage(file: File, modifier: Modifier = Modifier, maxSide: Int = 1600) {
    val bitmap by produceState<ImageBitmap?>(null, file, maxSide) {
        value = withContext(Dispatchers.IO) { loadImage(file, maxSide)?.asImageBitmap() }
    }
    val loaded = bitmap
    if (loaded != null) {
        Image(loaded, stringResource(R.string.picture), modifier, contentScale = ContentScale.Fit)
    } else {
        Box(modifier)
    }
}

/** "Type", "Pick", "Match" or "Speed". */
@StringRes
fun modeLabel(mode: QuizMode) = when (mode) {
    QuizMode.Typed -> R.string.mode_type
    QuizMode.Pick -> R.string.mode_pick
    QuizMode.Match -> R.string.mode_match
    QuizMode.Speed -> R.string.mode_speed
}

/**
 * How many cards are due: "2", or when none are, a check with the level every card
 * has reached ("✓2"). Null when no card can be asked this way.
 */
@Composable
fun dueText(progress: Progress): String? {
    val lowest = progress.lowest ?: return null
    return if (progress.due == 0) stringResource(R.string.cleared_to, lowest) else progress.due.toString()
}

/** A label with its due count: "Pick 2", "Pick ✓2", or just "Pick" when no card can be asked that way. */
@Composable
fun dueLabel(label: String, progress: Progress): String =
    dueText(progress)?.let { stringResource(R.string.label_due, label, it) } ?: label

/** Plays [file], or stops it while it plays. [large] for a prompt that is a sound. */
@Composable
fun SoundButton(file: File, modifier: Modifier = Modifier, large: Boolean = false) {
    val player = LocalSoundPlayer.current
    val playing = player.playing == file
    val icon = painterResource(if (playing) R.drawable.ic_stop else R.drawable.ic_sound)
    val description = stringResource(if (playing) R.string.stop_sound else R.string.play_sound)
    val onClick = { if (playing) player.stop() else player.play(file) }
    if (large) {
        FilledTonalIconButton(onClick = onClick, modifier = modifier.size(96.dp)) {
            Icon(icon, description, Modifier.size(48.dp))
        }
    } else {
        IconButton(onClick = onClick, modifier = modifier) { Icon(icon, description) }
    }
}

/** The play sign, or the stop sign while [file] plays: [SoundButton]'s look, on a tile that is itself the button. */
@Composable
fun SoundIcon(file: File, modifier: Modifier = Modifier) {
    val playing = LocalSoundPlayer.current.playing == file
    Box(modifier.size(48.dp), contentAlignment = Alignment.Center) {
        Icon(
            painterResource(if (playing) R.drawable.ic_stop else R.drawable.ic_sound),
            stringResource(if (playing) R.string.stop_sound else R.string.play_sound),
        )
    }
}

/**
 * Plays [file] by itself once for [key], and again only for a new [key]: not
 * when the screen is built anew, as turning the phone does. [onDone] runs when
 * that playing ends.
 */
@Composable
fun PlayOnce(key: String, file: File, onDone: () -> Unit = {}) {
    val player = LocalSoundPlayer.current
    var played by rememberSaveable { mutableStateOf<String?>(null) }
    val done by rememberUpdatedState(onDone)
    LaunchedEffect(key) {
        if (played != key) {
            played = key
            player.play(file) { done() }
        }
    }
}

/**
 * A card's prompt in a session: its picture, its sound or its text. A picture's
 * or a sound's own text waits until the card is answered (AfterAnswerScreen).
 * A sound plays by itself once per [playKey] (a new card or round);
 * [onListened] runs when that playing ends, so an answer timer can start from there.
 */
@Composable
fun Prompt(card: Card, direction: Direction, mediaDir: File, pictureHeight: Dp, playKey: Any, onListened: () -> Unit) {
    val media = card.promptMedia(direction)
    if (media != null && isSound(media)) {
        val file = File(mediaDir, media)
        PlayOnce(playKey.toString(), file, onListened)
        Box(Modifier.fillMaxWidth(), contentAlignment = Alignment.Center) { SoundButton(file, large = true) }
    } else if (media != null) {
        CardImage(
            File(mediaDir, media),
            Modifier
                .fillMaxWidth()
                .heightIn(max = pictureHeight),
        )
    }
    val prompt = card.prompt(direction)
    if (media == null && prompt.isNotBlank()) {
        // A text prompt can be copied, to look it up elsewhere; a file's own text waits for the answer.
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text(prompt, Modifier.weight(1f, fill = false), style = MaterialTheme.typography.headlineMedium)
            CopyButton(prompt)
        }
    }
}

/** How long the copy button shows its check mark. */
private const val COPIED_MILLIS = 1500L

/**
 * Puts [text] on the clipboard (eb's reports of 2026-12-12, from Latin prompts:
 * "Copy to clipboard", "Perhaps a copy icon?"). For a moment the icon turns into
 * a check, since Android 9 itself says nothing when something is copied.
 */
@Composable
fun CopyButton(text: String) {
    val copy = rememberCopyText()
    var copied by remember(text) { mutableStateOf(false) }
    LaunchedEffect(copied) {
        if (copied) {
            delay(COPIED_MILLIS)
            copied = false
        }
    }
    IconButton(onClick = {
        copy(text)
        copied = true
    }) {
        Icon(
            painterResource(if (copied) R.drawable.ic_done else R.drawable.ic_copy),
            stringResource(if (copied) R.string.copied else R.string.copy_text),
        )
    }
}

/** Peek and the hint it shows take the same height, so nothing moves when it is tapped (unless the hint is long). */
private val PEEK_HEIGHT = 40.dp

/**
 * A card's [hint] behind a Peek button (Type and Pick): a tap shows the hint
 * in the button's place, and the card counts as missed. Nothing else on
 * screen changes. Shows nothing for a card without a hint.
 */
@Composable
fun Peek(hint: String, peeked: Boolean, onPeek: () -> Unit, modifier: Modifier = Modifier) {
    if (hint.isBlank()) return
    Box(modifier.heightIn(min = PEEK_HEIGHT), contentAlignment = Alignment.CenterStart) {
        if (peeked) PeekedHint(hint) else PeekButton(enabled = true, onPeek)
    }
}

@Composable
fun PeekButton(enabled: Boolean, onPeek: () -> Unit) {
    TextButton(onClick = onPeek, enabled = enabled) { Text(stringResource(R.string.peek)) }
}

/** A hint on show, after Peek, in full; on a Match tile, in [tileStyle]. */
@Composable
fun PeekedHint(hint: String, modifier: Modifier = Modifier, tileStyle: TextStyle? = null) {
    Text(
        hint,
        modifier = modifier,
        color = MaterialTheme.colorScheme.tertiary,
        style = tileStyle ?: MaterialTheme.typography.titleMedium,
        textAlign = if (tileStyle != null) TextAlign.Center else TextAlign.Start,
    )
}

/** Tags a Pick choice with its card, so tests can find sounds, which look alike. */
fun choiceTag(id: Long) = "choice:$id"

/** Tags a Match tile with its card and column, for the same reason. */
fun tileTag(id: Long, sideA: Boolean) = if (sideA) "tile:a:$id" else "tile:b:$id"

/**
 * A sound among Pick choices or Match tiles: its play button, with "Sound 2"
 * beside it. Without [button], the play sign only, for a tile that plays when tapped.
 */
@Composable
fun SoundTileContent(file: File, number: Int, button: Boolean = true) {
    Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
        if (button) SoundButton(file) else SoundIcon(file)
        Text(stringResource(R.string.sound_number, number), style = MaterialTheme.typography.titleMedium)
    }
}

/**
 * A card in a list of names (after a session, so a file's own text may show):
 * its prompt's text, else its answer's, else "Picture" or "Sound".
 */
@Composable
fun cardName(card: Card, direction: Direction): String {
    val prompt = card.promptMedia(direction)
    return when {
        card.prompt(direction).isNotBlank() -> card.prompt(direction)
        card.answer(direction).isNotBlank() -> card.answer(direction)
        else -> stringResource(if (isSound(prompt)) R.string.sound else R.string.picture)
    }
}
