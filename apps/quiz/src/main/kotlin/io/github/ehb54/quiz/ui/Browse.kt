package io.github.ehb54.quiz.ui

import androidx.annotation.StringRes
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.ListItem
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.pluralStringResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import io.github.ehb54.quiz.R
import io.github.ehb54.quiz.engine.Filter
import io.github.ehb54.quiz.engine.formatGroup
import io.github.ehb54.quiz.engine.parseGroup
import io.github.ehb54.core.ui.R as CoreR

/** The groups and the flat view, as the quiz list and the sample library share them (engine/Groups.kt). */

/** "German › History". */
@Composable
fun pathText(path: List<String>): String = path.reduce { outer, inner -> stringResource(R.string.group_in, outer, inner) }

/** The back arrow in a top bar. */
@Composable
fun BackIcon(onBack: () -> Unit) {
    IconButton(onClick = onBack) {
        Icon(painterResource(CoreR.drawable.core_ui_ic_back), stringResource(R.string.back))
    }
}

/** The search field and, behind Filters, the [filters]: either leads to the flat view. */
@OptIn(ExperimentalLayoutApi::class)
@Composable
fun SearchBar(path: List<String>, browse: Browse, filters: List<Filter>, onBrowse: ((Browse) -> Browse) -> Unit) {
    // The field keeps its own text: it must not lag behind the keyboard.
    var text by rememberSaveable(browse.cleared) { mutableStateOf(browse.query) }
    var open by rememberSaveable { mutableStateOf(false) }
    val focus = LocalFocusManager.current
    Column(Modifier.padding(horizontal = 16.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            OutlinedTextField(
                value = text,
                onValueChange = { typed ->
                    text = typed
                    onBrowse { it.copy(query = typed) }
                },
                modifier = Modifier.weight(1f),
                placeholder = {
                    val place = path.lastOrNull()
                    Text(
                        if (place == null) stringResource(R.string.search) else stringResource(R.string.search_in, place),
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                },
                trailingIcon = if (!browse.flat) null else {
                    {
                        IconButton(onClick = {
                            focus.clearFocus()
                            onBrowse { it.clear() }
                        }) { Icon(painterResource(R.drawable.ic_clear), stringResource(R.string.clear_search)) }
                    }
                },
                keyboardOptions = KeyboardOptions(imeAction = ImeAction.Search),
                keyboardActions = KeyboardActions(onSearch = { focus.clearFocus() }),
                singleLine = true,
            )
            TextButton(onClick = { open = !open }) { Text(stringResource(R.string.filters)) }
        }
        // Filters in use stay in sight.
        if (open || browse.filters.isNotEmpty()) {
            FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                filters.forEach { filter ->
                    FilterChip(
                        selected = filter in browse.filters,
                        onClick = { onBrowse { it.toggle(filter) } },
                        label = { Text(stringResource(filterLabel(filter))) },
                    )
                }
            }
        }
    }
}

@StringRes
private fun filterLabel(filter: Filter) = when (filter) {
    Filter.Pictures -> R.string.filter_pictures
    Filter.Sounds -> R.string.filter_sounds
    Filter.Due -> R.string.filter_due
    Filter.Started -> R.string.filter_started
    Filter.Favorites -> R.string.filter_favorites
    Filter.Recent -> R.string.filter_recent
    Filter.NotAdded -> R.string.filter_not_added
    Filter.Update -> R.string.filter_update
}

/**
 * A group in a list; a tap opens it. In the flat view [where] says which group it is
 * in. A [favorite] has its heart; [trailing] takes the place of the heart and the arrow.
 */
@Composable
fun FolderRow(
    name: String,
    summary: String,
    onOpen: () -> Unit,
    where: List<String> = emptyList(),
    favorite: Boolean = false,
    trailing: (@Composable () -> Unit)? = null,
) {
    ListItem(
        overlineContent = if (where.isEmpty()) null else ({ Text(pathText(where)) }),
        headlineContent = { Text(name) },
        supportingContent = { Text(summary) },
        trailingContent = trailing ?: {
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically) {
                if (favorite) FavoriteIcon()
                Text(stringResource(R.string.group_arrow), style = MaterialTheme.typography.titleLarge)
            }
        },
        modifier = Modifier.clickable(onClick = onOpen),
    )
}

/** Beside a favorite in a list, a quiz or a group. */
@Composable
fun FavoriteIcon() {
    Icon(painterResource(R.drawable.ic_heart), stringResource(R.string.favorite), tint = MaterialTheme.colorScheme.primary)
}

/** The heart in the top bar of a quiz's page and of a group: hearts it, or takes its heart away. */
@Composable
fun FavoriteButton(favorite: Boolean, onToggle: () -> Unit) {
    IconButton(onClick = onToggle) {
        if (favorite) {
            Icon(
                painterResource(R.drawable.ic_heart),
                stringResource(R.string.favorite_remove),
                tint = MaterialTheme.colorScheme.primary,
            )
        } else {
            Icon(painterResource(R.drawable.ic_heart_outline), stringResource(R.string.favorite_add))
        }
    }
}

/** "6 groups · 38 quizzes", or just "38 quizzes" for a group without groups in it. */
@Composable
fun folderSummary(groups: Int, quizzes: Int): String {
    val count = pluralStringResource(R.plurals.quiz_count, quizzes, quizzes)
    return if (groups == 0) count else stringResource(R.string.two_parts, pluralStringResource(R.plurals.group_count, groups, groups), count)
}

/** Above the flat view: how many it found, "1 group · 3 quizzes" with favorite groups among them. */
@Composable
fun FoundLine(quizzes: Int, groups: Int = 0) {
    Text(
        when {
            quizzes > 0 -> folderSummary(groups, quizzes)
            groups > 0 -> pluralStringResource(R.plurals.group_count, groups, groups)
            else -> stringResource(R.string.nothing_found)
        },
        Modifier.padding(horizontal = 16.dp, vertical = 8.dp),
        style = MaterialTheme.typography.bodyMedium,
    )
}

/** Puts a quiz in a group: one of [groups], or any name typed. */
@Composable
fun GroupDialog(path: List<String>, groups: List<List<String>>, onDismiss: () -> Unit, onMove: (List<String>) -> Unit) {
    var text by rememberSaveable { mutableStateOf(formatGroup(path)) }
    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text(stringResource(R.string.move_to_group)) },
        text = {
            Column {
                OutlinedTextField(
                    value = text,
                    onValueChange = { text = it },
                    label = { Text(stringResource(R.string.group_name)) },
                    supportingText = { Text(stringResource(R.string.group_hint)) },
                    singleLine = true,
                )
                Column(
                    Modifier
                        .heightIn(max = 240.dp)
                        .verticalScroll(rememberScrollState()),
                ) {
                    (listOf(emptyList<String>()) + groups).forEach { group ->
                        Text(
                            if (group.isEmpty()) stringResource(R.string.no_group) else formatGroup(group),
                            Modifier
                                .fillMaxWidth()
                                .clickable { text = formatGroup(group) }
                                .padding(vertical = 12.dp),
                        )
                    }
                }
            }
        },
        confirmButton = { TextButton(onClick = { onMove(parseGroup(text)) }) { Text(stringResource(R.string.move)) } },
        dismissButton = { TextButton(onClick = onDismiss) { Text(stringResource(R.string.cancel)) } },
    )
}
