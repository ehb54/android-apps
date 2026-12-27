package io.github.ehb54.quiz.ui

import android.net.Uri
import androidx.activity.compose.BackHandler
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.FloatingActionButton
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.ListItem
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.SnackbarHost
import androidx.compose.material3.SnackbarHostState
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.pluralStringResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.unit.dp
import io.github.ehb54.quiz.R
import io.github.ehb54.quiz.data.ReportProblem
import io.github.ehb54.quiz.engine.Filter
import io.github.ehb54.quiz.engine.NameSearch
import io.github.ehb54.quiz.engine.SearchTexts
import io.github.ehb54.quiz.engine.existing
import io.github.ehb54.quiz.engine.favoriteFolders
import io.github.ehb54.quiz.engine.inListOrder
import io.github.ehb54.quiz.engine.isIn
import io.github.ehb54.quiz.engine.level
import io.github.ehb54.quiz.engine.passes
import io.github.ehb54.quiz.engine.path
import io.github.ehb54.quiz.model.Direction
import io.github.ehb54.quiz.model.Quiz
import io.github.ehb54.quiz.model.QuizMode
import java.time.Instant
import java.time.LocalDate
import java.time.ZoneId
import java.time.temporal.ChronoUnit
import io.github.ehb54.core.ui.R as CoreR

private val quizFilters = listOf(Filter.Favorites, Filter.Recent, Filter.Pictures, Filter.Sounds, Filter.Due, Filter.Started)

/**
 * The quizzes, in their groups; searching or filtering lists them flat instead.
 * An open group has a heart ([onFavoriteGroup]; the [favoriteGroups] come first among
 * the favorites), and its menu can delete it with all it holds ([onDeleteGroup]), after asking.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun QuizListScreen(
    quizzes: List<Quiz>,
    favoriteGroups: Set<List<String>>,
    browse: Browse,
    snackbar: SnackbarHostState,
    onOpen: (String) -> Unit,
    onCreate: (String) -> Unit,
    onImport: (Uri) -> Unit,
    onSamples: () -> Unit,
    onBrowse: ((Browse) -> Browse) -> Unit,
    onReport: (ReportProblem, String) -> Unit,
    onFavoriteGroup: (List<String>) -> Unit,
    onDeleteGroup: (List<String>) -> Unit,
) {
    val path = remember(quizzes, browse.path) { existing(quizzes, browse.path) { it.path } }
    fun back() = onBrowse { it.copy(path = path).back() }
    var creating by rememberSaveable { mutableStateOf(false) }
    var language by rememberSaveable { mutableStateOf(false) }
    var deleting by rememberSaveable { mutableStateOf(false) }
    val importer = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri != null) onImport(uri)
    }

    BackHandler(enabled = browse.flat || path.isNotEmpty(), onBack = ::back)

    Scaffold(
        topBar = {
            TopAppBar(
                title = { GroupTitle(path, stringResource(R.string.app_name)) },
                navigationIcon = { if (browse.flat || path.isNotEmpty()) BackIcon(::back) },
                actions = {
                    if (path.isNotEmpty()) FavoriteButton(path in favoriteGroups) { onFavoriteGroup(path) }
                    ScreenReportButton(onReport)
                    OverflowMenu(
                        listOfNotNull(
                            R.string.import_quiz to { importer.launch(arrayOf("*/*")) },
                            R.string.sample_quizzes to onSamples,
                            R.string.language to { language = true },
                            // In a group, at any depth: the group and everything in it.
                            if (path.isEmpty()) null else R.string.delete_group to { deleting = true },
                        ),
                    )
                },
            )
        },
        floatingActionButton = {
            FloatingActionButton(onClick = { creating = true }) {
                Icon(painterResource(CoreR.drawable.core_ui_ic_add), stringResource(R.string.new_quiz))
            }
        },
        snackbarHost = { SnackbarHost(snackbar) },
    ) { insets ->
        if (quizzes.isEmpty()) {
            Text(
                stringResource(R.string.no_quizzes),
                Modifier
                    .padding(insets)
                    .padding(24.dp),
                style = MaterialTheme.typography.bodyLarge,
            )
        } else {
            Column(Modifier.padding(insets)) {
                SearchBar(path, browse, quizFilters, onBrowse)
                // The group's groups and quizzes; or, flat, every quiz below it that matches.
                val here = remember(quizzes, path) { level(quizzes, path) { it.path } }
                val texts = remember(quizzes) { SearchTexts() }
                val liked = remember(quizzes, favoriteGroups, path, browse) {
                    favoriteFolders(quizzes, favoriteGroups, path, NameSearch(browse.query, texts), browse.filters)
                }
                val found = remember(quizzes, path, browse) {
                    if (browse.flat) {
                        val search = NameSearch(browse.query, texts)
                        val matching = quizzes.filter { quiz ->
                            quiz.path.isIn(path) && search.finds(quiz.name, quiz.path) && browse.filters.all { quiz.passes(it) }
                        }
                        inListOrder(matching, browse.filters)
                    } else {
                        emptyList()
                    }
                }
                val recent = Filter.Recent in browse.filters
                LazyColumn {
                    if (browse.flat) {
                        item { FoundLine(found.size, liked.size) }
                    }
                    items(if (browse.flat) liked else here.folders, key = { "group:${it.path}" }) { folder ->
                        FolderRow(
                            folder.name,
                            folderSummary(folder.groups, folder.items.size),
                            onOpen = { onBrowse { it.open(folder.path) } },
                            where = if (browse.flat) folder.path.dropLast(1) else emptyList(),
                            favorite = folder.path in favoriteGroups,
                        )
                        HorizontalDivider()
                    }
                    items(if (browse.flat) found else here.items, key = { it.id }) { quiz ->
                        // Flat, where the quiz is; with Recently played, also when it was played.
                        val where = if (browse.flat && quiz.path.isNotEmpty()) pathText(quiz.path) else null
                        val played = if (recent) quiz.lastPlayed?.let { playedText(it) } else null
                        val overline = listOfNotNull(played, where).takeIf { it.isNotEmpty() }
                            ?.reduce { first, second -> stringResource(R.string.two_parts, first, second) }
                        ListItem(
                            overlineContent = if (overline != null) {
                                { Text(overline) }
                            } else {
                                null
                            },
                            headlineContent = { Text(quiz.name) },
                            supportingContent = { Text(cardsAndDue(quiz)) },
                            trailingContent = if (quiz.favorite) ({ FavoriteIcon() }) else null,
                            modifier = Modifier.clickable { onOpen(quiz.id) },
                        )
                        HorizontalDivider()
                    }
                    // Room to scroll the last quiz out from under the + button.
                    item { Spacer(Modifier.height(88.dp)) }
                }
            }
        }
    }

    if (creating) {
        NameDialog(R.string.new_quiz, "", onDismiss = { creating = false }) {
            creating = false
            onCreate(it)
        }
    }
    if (language) {
        LanguageDialog(onDismiss = { language = false })
    }
    if (deleting && path.isNotEmpty()) {
        val count = quizzes.count { it.path.isIn(path) }
        ConfirmDialog(
            pluralStringResource(R.plurals.delete_group_confirm, count, path.last(), count),
            R.string.delete_group,
            onDismiss = { deleting = false },
        ) {
            deleting = false
            onDeleteGroup(path)
        }
    }
}

/** When a quiz was last played, by days on the calendar: "Played today", "Played yesterday", "Played 3 days ago". */
@Composable
private fun playedText(millis: Long): String {
    val zone = ZoneId.systemDefault()
    val day = Instant.ofEpochMilli(millis).atZone(zone).toLocalDate()
    val days = ChronoUnit.DAYS.between(day, LocalDate.now(zone)).toInt().coerceAtLeast(0)
    return when (days) {
        0 -> stringResource(R.string.played_today)
        1 -> stringResource(R.string.played_yesterday)
        else -> pluralStringResource(R.plurals.played_days_ago, days, days)
    }
}

@Composable
fun cardsAndDue(quiz: Quiz): String {
    // What is due in each mode, Type and Pick both ways (→ A to B, ← B to A):
    // "14 cards · Type →14 ←3 · Pick →2 ←✓1 · Match ✓2". A mode or direction
    // that no card can be asked in is left out. Speed has no due counts: its
    // levels go up by themselves.
    val cards = pluralStringResource(R.plurals.card_count, quiz.cards.size, quiz.cards.size)
    return QuizMode.entries.filter { it != QuizMode.Speed }.fold(cards) { line, mode ->
        val counts = if (mode == QuizMode.Match) {
            listOfNotNull(dueText(quiz.progress(mode)))
        } else {
            Direction.entries.mapNotNull { direction ->
                dueText(quiz.progress(mode, direction))?.let {
                    stringResource(if (direction == Direction.AToB) R.string.due_ab else R.string.due_ba, it)
                }
            }
        }
        if (counts.isEmpty()) {
            line
        } else {
            val both = counts.reduce { first, second -> stringResource(R.string.both_ways, first, second) }
            val label = stringResource(R.string.label_due, stringResource(modeLabel(mode)), both)
            stringResource(R.string.two_parts, line, label)
        }
    }
}
