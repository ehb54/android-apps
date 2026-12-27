package io.github.ehb54.quiz.ui

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.style.TextOverflow
import io.github.ehb54.quiz.R
import io.github.ehb54.quiz.engine.path
import io.github.ehb54.quiz.model.Quiz

/*
 * The titles in the top bars. They have one line, which the buttons beside them
 * leave short, so a long name ends in "…"; a tap shows it whole (eb's report of
 * 2026-12-26: "Should be able to read the full title somehow, e.g. touching it").
 */

/** The quiz's name in a top bar; a tap shows it whole, with the group the quiz is in. */
@Composable
fun QuizTitle(quiz: Quiz) {
    var full by rememberSaveable { mutableStateOf(false) }
    QuizTitle(quiz, full) { full = it }
}

/**
 * The same for a session, which keeps whether the name shows in [full]: a timed
 * card's clock stops meanwhile, and [fullTitleEntry] in the ⋮ menu shows it too,
 * since Speed's buttons leave the title no room at all on a phone.
 */
@Composable
fun QuizTitle(quiz: Quiz, full: Boolean, onFull: (Boolean) -> Unit) {
    TappedTitle(quiz.name, quiz.path, full, onFull) { tap ->
        Text(quiz.name, tap, maxLines = 1, overflow = TextOverflow.Ellipsis)
    }
}

/** An entry for [OverflowMenu] that does what a tap on the title does. */
fun fullTitleEntry(onFull: (Boolean) -> Unit): List<Pair<Int, () -> Unit>> = listOf(R.string.full_title to { onFull(true) })

/** The group open, with the groups around it; or [top], outside any group. */
@Composable
fun GroupTitle(path: List<String>, top: String) {
    if (path.isEmpty()) {
        Text(top, maxLines = 1, overflow = TextOverflow.Ellipsis)
        return
    }
    var full by rememberSaveable { mutableStateOf(false) }
    TappedTitle(path.last(), path.dropLast(1), full, { full = it }) { tap ->
        Column(tap) {
            Text(path.last(), maxLines = 1, overflow = TextOverflow.Ellipsis)
            if (path.size > 1) {
                Text(
                    pathText(path.dropLast(1)),
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                    style = MaterialTheme.typography.labelMedium,
                )
            }
        }
    }
}

/**
 * The [title] line, which a tap opens through the modifier it is given; and, while
 * [full], the whole [name] over the screen, with the group [path] it is in.
 */
@Composable
private fun TappedTitle(
    name: String,
    path: List<String>,
    full: Boolean,
    onFull: (Boolean) -> Unit,
    title: @Composable (Modifier) -> Unit,
) {
    title(Modifier.clickable(onClickLabel = stringResource(R.string.full_title)) { onFull(true) })
    if (full) {
        AlertDialog(
            onDismissRequest = { onFull(false) },
            title = { Text(name, Modifier.verticalScroll(rememberScrollState())) },
            text = if (path.isEmpty()) null else ({ Text(pathText(path)) }),
            confirmButton = { TextButton(onClick = { onFull(false) }) { Text(stringResource(R.string.ok)) } },
        )
    }
}
