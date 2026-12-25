package io.github.ehb54.quiz.ui

import android.text.format.Formatter
import androidx.activity.compose.BackHandler
import androidx.annotation.StringRes
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.ListItem
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.SnackbarHost
import androidx.compose.material3.SnackbarHostState
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.pluralStringResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import io.github.ehb54.quiz.R
import io.github.ehb54.quiz.data.ReportScreen
import io.github.ehb54.quiz.engine.Filter
import io.github.ehb54.quiz.engine.NameSearch
import io.github.ehb54.quiz.engine.SampleEntry
import io.github.ehb54.quiz.engine.SampleFile
import io.github.ehb54.quiz.engine.SampleStatus
import io.github.ehb54.quiz.engine.SearchTexts
import io.github.ehb54.quiz.engine.existing
import io.github.ehb54.quiz.engine.isIn
import io.github.ehb54.quiz.engine.level
import io.github.ehb54.quiz.engine.passes
import io.github.ehb54.quiz.engine.path
import io.github.ehb54.quiz.engine.sampleStatus
import io.github.ehb54.quiz.model.Quiz

private val sampleFilters = listOf(Filter.Pictures, Filter.Sounds, Filter.NotAdded, Filter.Update)

/**
 * The sample library: every sample quiz on the download site (or built into
 * the app), in its groups, whether it is added here, and buttons to add,
 * update or remove it, or all of a file's or a group's. Searching or
 * filtering lists them flat instead.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun SamplesScreen(state: UiState, vm: QuizViewModel, snackbar: SnackbarHostState) {
    val library = state.library
    val browse = state.sampleBrowse
    val files = library.catalog?.files.orEmpty()
    val path = remember(files, browse.path) { existing(files, browse.path) { it.path } }
    /** Source of the sample whose removal waits for confirmation. */
    var removing by rememberSaveable { mutableStateOf<String?>(null) }

    fun back() {
        if (browse.flat || path.isNotEmpty()) vm.browseSamples { it.copy(path = path).back() } else vm.showList()
    }
    fun added(entry: SampleEntry) = state.quizFrom(entry.source)
    fun sources(entries: List<SampleEntry>, status: SampleStatus) =
        entries.filter { it.source !in library.busy && sampleStatus(it, added(it)) == status }.map { it.source }
    fun below() = files.filter { it.path.isIn(path) }.flatMap { it.quizzes }
    // The group's groups, each with all the quizzes below it, and files.
    val here = remember(files, path) { level(files, path) { it.path } }
    val folders = remember(here) { here.folders.map { folder -> folder to folder.items.flatMap { it.quizzes } } }
    // Flat, the files below with the quizzes that match.
    val texts = remember(files) { SearchTexts() }
    val found = remember(files, path, browse, state.quizzes) {
        if (browse.flat) {
            val search = NameSearch(browse.query, texts)
            files.filter { it.path.isIn(path) }.map { file ->
                file.copy(
                    quizzes = file.quizzes.filter { entry ->
                        search.finds(entry.name, file.path) && browse.filters.all { entry.passes(it, added(entry)) }
                    },
                )
            }.filter { it.quizzes.isNotEmpty() }
        } else {
            emptyList()
        }
    }

    BackHandler(onBack = ::back)

    Scaffold(
        topBar = {
            TopAppBar(
                title = { GroupTitle(path, stringResource(R.string.samples_title)) },
                navigationIcon = { BackIcon(::back) },
                actions = {
                    ScreenReportButton { problem, note -> vm.reportScreen(ReportScreen.Samples, null, problem, note) }
                    OverflowMenu(
                        listOf(
                            R.string.check_updates to vm::refreshLibrary,
                            // All that the group open here holds.
                            R.string.add_all to { vm.addSamples(sources(below(), SampleStatus.NotAdded)) },
                            R.string.update_all to { vm.updateSamples(sources(below(), SampleStatus.UpdateAvailable)) },
                        ),
                    )
                },
            )
        },
        snackbarHost = { SnackbarHost(snackbar) },
    ) { insets ->
        Column(Modifier.padding(insets)) {
            if (files.isNotEmpty()) SearchBar(path, browse, sampleFilters, vm::browseSamples)
            LazyColumn {
                if (path.isEmpty() && !browse.flat) {
                    item {
                        LibraryStatus(library)
                        HorizontalDivider()
                    }
                }
                val shown = if (browse.flat) found else here.items
                if (browse.flat) {
                    item { FoundLine(shown.sumOf { it.quizzes.size }) }
                } else {
                    items(folders, key = { (folder, _) -> "group:${folder.path}" }) { (folder, entries) ->
                        val summary = folderSummary(folder.groups, entries.size)
                        val count = entries.count { added(it) != null }
                        FolderRow(
                            folder.name,
                            if (count == 0) summary else stringResource(R.string.two_parts, summary, pluralStringResource(R.plurals.added_count, count, count)),
                            onOpen = { vm.browseSamples { it.open(folder.path) } },
                        ) {
                            AllButtons(
                                folder.name,
                                missing = sources(entries, SampleStatus.NotAdded),
                                outdated = sources(entries, SampleStatus.UpdateAvailable),
                                vm,
                            )
                        }
                        HorizontalDivider()
                    }
                }
                shown.forEach { file ->
                    // Flat, each quiz says where it is; a file's heading would come between every few.
                    if (!browse.flat) {
                        item(key = "file:${file.file}") {
                            FileHeader(file) {
                                if (file.quizzes.size > 1) {
                                    AllButtons(
                                        file.file.substringBeforeLast('.'),
                                        missing = sources(file.quizzes, SampleStatus.NotAdded),
                                        outdated = sources(file.quizzes, SampleStatus.UpdateAvailable),
                                        vm,
                                    )
                                }
                            }
                        }
                    }
                    items(file.quizzes, key = { it.source }) { entry ->
                        SampleRow(
                            entry = entry,
                            group = if (browse.flat) file.path else emptyList(),
                            added = added(entry),
                            busy = entry.source in library.busy,
                            onAdd = { vm.addSamples(listOf(entry.source)) },
                            onUpdate = { vm.updateSamples(listOf(entry.source)) },
                            onRemove = { removing = entry.source },
                        )
                        HorizontalDivider()
                    }
                }
                // Room to scroll the last sample out from under a snackbar.
                item { Spacer(Modifier.height(88.dp)) }
            }
        }
    }

    removing?.let { source ->
        val name = state.quizFrom(source)?.name
        if (name == null) {
            removing = null
        } else {
            ConfirmDialog(
                stringResource(R.string.remove_sample_confirm, name),
                R.string.remove,
                onDismiss = { removing = null },
            ) {
                removing = null
                vm.removeSample(source)
            }
        }
    }
}

/** Whether the list is the download site's of just now. */
@Composable
private fun LibraryStatus(library: LibraryState) {
    val status = when {
        library.loading -> R.string.library_loading
        library.catalog == null -> R.string.library_none
        library.online -> R.string.library_online
        else -> R.string.library_offline
    }
    Text(
        stringResource(status),
        Modifier.padding(horizontal = 16.dp, vertical = 12.dp),
        style = MaterialTheme.typography.bodyMedium,
    )
}

/** Add all for the [missing] quizzes of a file or a group [name], and Update all for the [outdated] ones, each while there are any. */
@Composable
private fun AllButtons(name: String, missing: List<String>, outdated: List<String>, vm: QuizViewModel) {
    Row {
        if (missing.isNotEmpty()) SampleButton(R.string.add_all, R.string.add_all_of, name) { vm.addSamples(missing) }
        if (outdated.isNotEmpty()) SampleButton(R.string.update_all, R.string.update_all_of, name) { vm.updateSamples(outdated) }
    }
}

/** A sample file's name, whether adding its quizzes needs a download, and its [buttons]. */
@Composable
private fun FileHeader(file: SampleFile, buttons: @Composable () -> Unit) {
    val where = if (file.builtIn) {
        stringResource(R.string.sample_built_in)
    } else {
        stringResource(R.string.sample_download, Formatter.formatShortFileSize(LocalContext.current, file.bytes))
    }
    Row(
        Modifier.padding(start = 16.dp, end = 16.dp, top = 16.dp, bottom = 4.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Text(
            stringResource(R.string.two_parts, file.file, where),
            Modifier.weight(1f),
            style = MaterialTheme.typography.labelLarge,
            color = MaterialTheme.colorScheme.primary,
        )
        buttons()
    }
}

@Composable
private fun SampleRow(
    entry: SampleEntry,
    group: List<String>,
    added: Quiz?,
    busy: Boolean,
    onAdd: () -> Unit,
    onUpdate: () -> Unit,
    onRemove: () -> Unit,
) {
    val status = sampleStatus(entry, added)
    val cards = pluralStringResource(R.plurals.card_count, entry.cards, entry.cards)
    // "26 cards · 26 sounds": pictures and sounds are what make a sample large.
    var size = cards
    for ((count, plural) in listOf(entry.pictures to R.plurals.picture_count, entry.sounds to R.plurals.sound_count)) {
        if (count > 0) size = stringResource(R.string.two_parts, size, pluralStringResource(plural, count, count))
    }
    val note = when {
        status == SampleStatus.UpdateAvailable -> stringResource(R.string.sample_update_available)
        added == null -> null
        added.name != entry.name -> stringResource(R.string.sample_added_as, added.name)
        else -> stringResource(R.string.sample_added)
    }
    ListItem(
        // One node for the name and its notes; the buttons stay separate.
        modifier = Modifier.semantics(mergeDescendants = true) {},
        overlineContent = if (group.isEmpty()) null else ({ Text(pathText(group)) }),
        headlineContent = { Text(entry.name) },
        supportingContent = { Text(if (note != null) stringResource(R.string.two_parts, size, note) else size) },
        trailingContent = {
            Row(verticalAlignment = Alignment.CenterVertically) {
                when {
                    busy -> CircularProgressIndicator(Modifier.size(24.dp), strokeWidth = 2.dp)
                    status == SampleStatus.NotAdded -> SampleButton(R.string.add, R.string.add_named, entry.name, onAdd)
                    else -> {
                        if (status == SampleStatus.UpdateAvailable) {
                            SampleButton(R.string.update, R.string.update_named, entry.name, onUpdate)
                        }
                        SampleButton(R.string.remove, R.string.remove_named, entry.name, onRemove)
                    }
                }
            }
        },
    )
}

/** A text button whose spoken label names the sample ("Add Shapes"). */
@Composable
private fun SampleButton(@StringRes label: Int, @StringRes spoken: Int, name: String, onClick: () -> Unit) {
    val description = stringResource(spoken, name)
    TextButton(onClick = onClick, modifier = Modifier.semantics { contentDescription = description }) {
        Text(stringResource(label))
    }
}
