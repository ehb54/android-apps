package io.github.ehb54.quiz.ui

import androidx.activity.compose.BackHandler
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.annotation.StringRes
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.selection.toggleable
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.Button
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.FilterChip
import androidx.compose.material3.FloatingActionButton
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.ListItem
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.SnackbarHost
import androidx.compose.material3.SnackbarHostState
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.pluralStringResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import io.github.ehb54.quiz.R
import io.github.ehb54.quiz.data.ReportScreen
import io.github.ehb54.quiz.engine.exportsAsZip
import io.github.ehb54.quiz.engine.matchesQuery
import io.github.ehb54.quiz.engine.path
import io.github.ehb54.quiz.engine.speedCards
import io.github.ehb54.quiz.engine.speedContinues
import io.github.ehb54.quiz.engine.speedStartLevel
import io.github.ehb54.quiz.model.Card
import io.github.ehb54.quiz.model.Direction
import io.github.ehb54.quiz.model.Quiz
import io.github.ehb54.quiz.model.QuizMode
import io.github.ehb54.quiz.model.QuizSettings
import io.github.ehb54.quiz.model.isSound
import java.io.File
import io.github.ehb54.core.ui.R as CoreR

private enum class DetailDialog { None, Rename, Move, Reset, Delete }

private val thresholds = (0..10).toList()
private val timerSteps = listOf(0, 5, 10, 15, 20, 30, 45, 60, 90, 120)

/** Match mode: pairs per block. */
private val blockSizes = (3..10).toList()

/** Pick mode: choices per card. */
private val choiceCounts = (2..8).toList()

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun QuizDetailScreen(quiz: Quiz, groups: () -> List<List<String>>, vm: QuizViewModel, snackbar: SnackbarHostState) {
    /** Card being edited: null for none, 0 for a new card. */
    var editing by rememberSaveable { mutableStateOf<Long?>(null) }
    var dialog by rememberSaveable { mutableStateOf(DetailDialog.None) }
    val exportText = rememberLauncherForActivityResult(
        ActivityResultContracts.CreateDocument("application/octet-stream"),
    ) { uri -> if (uri != null) vm.exportQuiz(quiz.id, uri) }
    val exportZip = rememberLauncherForActivityResult(
        ActivityResultContracts.CreateDocument("application/zip"),
    ) { uri -> if (uri != null) vm.exportQuiz(quiz.id, uri) }
    // The search above the card list: the cards whose sides or hint have every word typed.
    var query by rememberSaveable(quiz.id) { mutableStateOf("") }
    val shown = remember(quiz.cards, query) { quiz.cards.withIndex().filter { it.value.matchesQuery(query) } }

    BackHandler(onBack = vm::showList)

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text(quiz.name, maxLines = 1, overflow = TextOverflow.Ellipsis) },
                navigationIcon = {
                    IconButton(onClick = vm::showList) {
                        Icon(painterResource(CoreR.drawable.core_ui_ic_back), stringResource(R.string.back))
                    }
                },
                actions = {
                    IconButton(onClick = { vm.toggleFavorite(quiz.id) }) {
                        if (quiz.favorite) {
                            Icon(
                                painterResource(R.drawable.ic_heart),
                                stringResource(R.string.favorite_remove),
                                tint = MaterialTheme.colorScheme.primary,
                            )
                        } else {
                            Icon(painterResource(R.drawable.ic_heart_outline), stringResource(R.string.favorite_add))
                        }
                    }
                    ScreenReportButton { problem, note -> vm.reportScreen(ReportScreen.QuizPage, quiz.id, problem, note) }
                    OverflowMenu(
                        listOf(
                            R.string.rename to { dialog = DetailDialog.Rename },
                            R.string.move_to_group to { dialog = DetailDialog.Move },
                            R.string.export to {
                                if (exportsAsZip(quiz)) {
                                    exportZip.launch("${quiz.name}.zip")
                                } else {
                                    exportText.launch("${quiz.name}.qzx")
                                }
                            },
                            R.string.reset_stats to { dialog = DetailDialog.Reset },
                            R.string.delete_quiz to { dialog = DetailDialog.Delete },
                        ),
                    )
                },
            )
        },
        floatingActionButton = {
            FloatingActionButton(onClick = { editing = 0L }) {
                Icon(painterResource(CoreR.drawable.core_ui_ic_add), stringResource(R.string.add_card))
            }
        },
        snackbarHost = { SnackbarHost(snackbar) },
    ) { insets ->
        LazyColumn(contentPadding = insets) {
            // A quiz with a text (a tale its questions are on) offers it first: read, then quiz.
            if (quiz.text.isNotEmpty()) {
                item {
                    OutlinedButton(
                        onClick = { vm.readText(quiz.id) },
                        modifier = Modifier.fillMaxWidth().padding(start = 16.dp, top = 16.dp, end = 16.dp),
                    ) {
                        Text(stringResource(R.string.read_text))
                    }
                }
            }
            item {
                SessionSettings(quiz, onChange = { vm.updateSettings(quiz.id, it) }, onStart = { vm.startQuiz(quiz.id) })
                HorizontalDivider()
            }
            if (quiz.cards.isNotEmpty()) {
                item { CardSearch(query, found = shown.size.takeIf { query.isNotBlank() }) { query = it } }
            }
            val speed = quiz.settings.mode == QuizMode.Speed
            // A card keeps its number in the quiz while a search leaves others out.
            items(shown, key = { it.value.id }) { (index, card) ->
                val millis = if (speed) card.speedMillis(quiz.settings.direction) else 0
                CardRow(index + 1, card, quiz.level(card), millis, vm.mediaDir) { editing = card.id }
            }
            // Room to scroll the last card out from under the + button.
            item { Spacer(Modifier.height(88.dp)) }
        }
    }

    editing?.let { id ->
        val card = quiz.card(id)
        CardEditor(
            card = card,
            mediaDir = vm.mediaDir,
            onPickPicture = vm::storePicture,
            onPickSound = vm::storeSound,
            onDismiss = { editing = null },
            onSave = {
                vm.saveCard(quiz.id, it)
                editing = null
            },
            onDelete = card?.let {
                {
                    vm.deleteCard(quiz.id, it.id)
                    editing = null
                }
            },
        )
    }

    when (dialog) {
        DetailDialog.None -> Unit
        DetailDialog.Rename -> NameDialog(R.string.rename, quiz.name, onDismiss = { dialog = DetailDialog.None }) {
            vm.renameQuiz(quiz.id, it)
            dialog = DetailDialog.None
        }
        DetailDialog.Move -> GroupDialog(quiz.path, remember { groups() }, onDismiss = { dialog = DetailDialog.None }) {
            vm.moveQuiz(quiz.id, it)
            dialog = DetailDialog.None
        }
        DetailDialog.Reset -> ConfirmDialog(
            stringResource(R.string.reset_stats_confirm, quiz.name),
            R.string.reset_stats,
            onDismiss = { dialog = DetailDialog.None },
        ) {
            vm.resetStats(quiz.id)
            dialog = DetailDialog.None
        }
        DetailDialog.Delete -> ConfirmDialog(
            stringResource(R.string.delete_quiz_confirm, quiz.name),
            R.string.delete_quiz,
            onDismiss = { dialog = DetailDialog.None },
        ) {
            dialog = DetailDialog.None
            vm.deleteQuiz(quiz.id)
        }
    }
}

@Composable
private fun SessionSettings(quiz: Quiz, onChange: (QuizSettings) -> Unit, onStart: () -> Unit) {
    val settings = quiz.settings
    Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            // Each chip says how many cards are due for it (Type and Pick in the current
            // direction), or with none due, the level every card has reached ("✓2").
            // Speed has no due count: its levels go up by themselves.
            QuizMode.entries.forEach { mode ->
                val label = stringResource(modeLabel(mode))
                FilterChip(
                    selected = settings.mode == mode,
                    onClick = { onChange(settings.copy(mode = mode)) },
                    label = { Text(if (mode == QuizMode.Speed) label else dueLabel(label, quiz.progress(mode))) },
                )
            }
        }
        // Match pairs both sides at once; the other modes ask one way round.
        if (settings.mode != QuizMode.Match) {
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Direction.entries.forEach { direction ->
                    val label = stringResource(
                        if (direction == Direction.AToB) R.string.direction_ab else R.string.direction_ba,
                    )
                    FilterChip(
                        selected = settings.direction == direction,
                        onClick = { onChange(settings.copy(direction = direction)) },
                        label = {
                            Text(
                                if (settings.mode == QuizMode.Speed) {
                                    label
                                } else {
                                    dueLabel(label, quiz.progress(settings.mode, direction))
                                },
                            )
                        },
                    )
                }
            }
        }
        // How many cards are at each level, so what a higher threshold would ask is in
        // plain view: "Level 2: 10 · 3: 4" (10 cards are not at level 3 yet).
        val levels = quiz.levels()
        if (levels.isNotEmpty()) {
            val counts = levels.map { (level, count) -> stringResource(R.string.level_cards, level, count) }
                .reduce { line, part -> stringResource(R.string.two_parts, line, part) }
            Text(stringResource(R.string.levels_line, counts), style = MaterialTheme.typography.bodyMedium)
        }
        if (settings.mode == QuizMode.Speed) {
            SlowestCards(quiz)
        } else {
            Stepper(
                stringResource(R.string.threshold),
                settings.threshold,
                thresholds,
                settings.threshold.toString(),
            ) { onChange(settings.copy(threshold = it)) }
        }
        if (settings.mode == QuizMode.Match) {
            Stepper(
                stringResource(R.string.block_size),
                settings.blockSize,
                blockSizes,
                settings.blockSize.toString(),
            ) { onChange(settings.copy(blockSize = it)) }
        } else {
            if (settings.mode == QuizMode.Pick || settings.mode == QuizMode.Speed) {
                Stepper(
                    stringResource(R.string.choices),
                    settings.choices,
                    choiceCounts,
                    settings.choices.toString(),
                ) { onChange(settings.copy(choices = it)) }
            }
            Stepper(
                stringResource(R.string.timer),
                settings.timerSeconds,
                timerSteps,
                if (settings.timerSeconds == 0) {
                    stringResource(R.string.timer_off)
                } else {
                    stringResource(R.string.seconds, settings.timerSeconds)
                },
            ) { onChange(settings.copy(timerSeconds = it)) }
        }
        if (settings.mode == QuizMode.Speed) {
            Toggle(stringResource(R.string.tighten), settings.tighten) { onChange(settings.copy(tighten = it)) }
        } else if (quiz.hasSoundAfter()) {
            // Speed never stops to show a card once answered.
            Toggle(stringResource(R.string.sound_after), settings.soundAfter) {
                onChange(settings.copy(soundAfter = it))
            }
        }
        Toggle(stringResource(R.string.shuffle), settings.shuffle) { onChange(settings.copy(shuffle = it)) }
        // Cards per session when no range is set. Steps go up to the quiz's size;
        // a size at or above it takes every due card, so it reads "all".
        val sessionSize = settings.sessionSize.takeIf { it < quiz.cards.size } ?: 0
        Stepper(
            stringResource(R.string.session_size),
            sessionSize,
            QuizSettings.sessionSizeSteps(quiz.cards.size),
            if (sessionSize <= 0) stringResource(R.string.all_cards) else sessionSize.toString(),
        ) { onChange(settings.copy(sessionSize = it)) }
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            Text(stringResource(R.string.range), Modifier.weight(1f))
            NumberField(settings.rangeFrom, "1", R.string.range_from) { onChange(settings.copy(rangeFrom = it)) }
            NumberField(settings.rangeTo, quiz.cards.size.toString(), R.string.range_to) {
                onChange(settings.copy(rangeTo = it))
            }
        }
        if (settings.mode == QuizMode.Speed) {
            SpeedStart(quiz, onStart)
        } else {
            val asked = quiz.sessionCards().size
            val due = quiz.due().size
            Button(onClick = onStart, enabled = asked > 0, modifier = Modifier.fillMaxWidth()) {
                Text(pluralStringResource(R.plurals.start_due, asked, asked))
            }
            if (asked < due) {
                Text(
                    pluralStringResource(R.plurals.due_in_all, due, due),
                    Modifier.fillMaxWidth(),
                    style = MaterialTheme.typography.bodySmall,
                    textAlign = TextAlign.Center,
                )
            }
        }
    }
}

/**
 * Speed mode's start button: the level a run starts at, and the cards below it
 * ("Start level 1 (6 cards)", or "Continue level 8 (6 cards)" where the last run got to).
 */
@Composable
private fun SpeedStart(quiz: Quiz, onStart: () -> Unit) {
    val level = quiz.speedStartLevel()
    val asked = quiz.speedCards().count { it.speedStats(quiz.settings.direction).level < level }
    val label = if (quiz.speedContinues()) R.plurals.continue_speed else R.plurals.start_speed
    Button(onClick = onStart, enabled = asked > 0, modifier = Modifier.fillMaxWidth()) {
        Text(pluralStringResource(label, asked, asked, level))
    }
}

/** A setting that is on or off: its label, and a switch. */
@Composable
private fun Toggle(label: String, value: Boolean, onChange: (Boolean) -> Unit) {
    Row(
        Modifier.toggleable(value = value, role = Role.Switch, onValueChange = onChange),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Text(label, Modifier.weight(1f))
        Switch(checked = value, onCheckedChange = null)
    }
}

/** Speed mode: the run's three slowest cards by their latest times ("Slowest: Q: 2.1 s · Y: 1.9 s"). */
@Composable
private fun SlowestCards(quiz: Quiz) {
    val direction = quiz.settings.direction
    val slowest = quiz.speedCards().filter { it.speedMillis(direction) > 0 }
        .sortedByDescending { it.speedMillis(direction) }
        .take(3)
    if (slowest.isEmpty()) return
    val names = slowest.map { stringResource(R.string.card_time, cardName(it, direction), it.speedMillis(direction) / 1000.0) }
        .reduce { line, part -> stringResource(R.string.two_parts, line, part) }
    Text(stringResource(R.string.slowest_line, names), style = MaterialTheme.typography.bodyMedium)
}

@Composable
private fun NumberField(value: Int?, placeholder: String, @StringRes label: Int, onChange: (Int?) -> Unit) {
    OutlinedTextField(
        value = value?.toString().orEmpty(),
        onValueChange = { text -> onChange(text.filter(Char::isDigit).take(5).toIntOrNull()?.takeIf { it > 0 }) },
        label = { Text(stringResource(label)) },
        placeholder = { Text(placeholder) },
        singleLine = true,
        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
        modifier = Modifier.width(96.dp),
    )
}

/** Tags the quiz page's search field, so tests can tell it from the range fields. */
const val CARD_SEARCH_TAG = "cardSearch"

/**
 * The search field above the card list, with a cross to clear it, and how many
 * cards match ([found]; null while nothing is typed).
 */
@Composable
private fun CardSearch(query: String, found: Int?, onChange: (String) -> Unit) {
    val focus = LocalFocusManager.current
    Column(Modifier.padding(horizontal = 16.dp, vertical = 8.dp)) {
        OutlinedTextField(
            value = query,
            onValueChange = onChange,
            modifier = Modifier
                .fillMaxWidth()
                .testTag(CARD_SEARCH_TAG),
            placeholder = { Text(stringResource(R.string.search_cards), maxLines = 1, overflow = TextOverflow.Ellipsis) },
            trailingIcon = if (query.isEmpty()) null else {
                {
                    IconButton(onClick = {
                        focus.clearFocus()
                        onChange("")
                    }) { Icon(painterResource(R.drawable.ic_clear), stringResource(R.string.clear_search)) }
                }
            },
            keyboardOptions = KeyboardOptions(imeAction = ImeAction.Search),
            keyboardActions = KeyboardActions(onSearch = { focus.clearFocus() }),
            singleLine = true,
        )
        if (found != null) {
            Text(
                if (found == 0) stringResource(R.string.nothing_found) else pluralStringResource(R.plurals.card_count, found, found),
                Modifier.padding(top = 8.dp),
                style = MaterialTheme.typography.bodyMedium,
            )
        }
    }
}

/** One card in the list, with its level; in speed mode, also its latest time ([millis], 0 for none). */
@Composable
private fun CardRow(number: Int, card: Card, level: Int, millis: Long, mediaDir: File, onClick: () -> Unit) {
    ListItem(
        leadingContent = { Text(number.toString(), style = MaterialTheme.typography.labelMedium) },
        headlineContent = { Side(card.a, card.mediaA, card.soundA, mediaDir) },
        supportingContent = { Side(card.b, card.mediaB, card.soundB, mediaDir) },
        trailingContent = {
            Text(
                if (millis > 0) {
                    stringResource(R.string.speed_level_time, level, millis / 1000.0)
                } else {
                    stringResource(R.string.level, level)
                },
            )
        },
        modifier = Modifier.clickable(onClick = onClick),
    )
}

/** A side in the card list: its picture or sound, its text (a file's own too), and a sound for after the answer. */
@Composable
private fun Side(text: String, media: String?, afterSound: String?, mediaDir: File) {
    Row(verticalAlignment = Alignment.CenterVertically) {
        if (media != null && isSound(media)) {
            SoundButton(File(mediaDir, media))
            if (text.isBlank()) Text(stringResource(R.string.sound))
        } else if (media != null) {
            CardImage(File(mediaDir, media), Modifier.height(48.dp), maxSide = 192)
        }
        if (text.isNotBlank()) {
            Text(text, Modifier.weight(1f, fill = false), maxLines = 2, overflow = TextOverflow.Ellipsis)
        }
        if (afterSound != null && !isSound(media)) SoundButton(File(mediaDir, afterSound))
    }
}
