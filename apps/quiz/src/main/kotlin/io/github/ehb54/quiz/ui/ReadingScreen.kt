package io.github.ehb54.quiz.ui

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import io.github.ehb54.quiz.R
import io.github.ehb54.quiz.data.ReportProblem
import io.github.ehb54.quiz.model.Quiz
import io.github.ehb54.core.ui.R as CoreR

/**
 * A quiz's text to read (a tale its questions are on), one paragraph after another. It opens
 * where reading last stopped; Back, the arrow's or the system's, goes back to the quiz's page
 * and hands [onClose] the paragraph then at the top. The text can be selected, to copy a word
 * or look it up.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ReadingScreen(quiz: Quiz, onClose: (Int) -> Unit, onReport: (ReportProblem, String) -> Unit) {
    val list = rememberLazyListState(quiz.readAt.coerceIn(0, quiz.text.lastIndex.coerceAtLeast(0)))
    val close = { onClose(list.firstVisibleItemIndex) }

    BackHandler(onBack = close)

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text(quiz.name, maxLines = 1, overflow = TextOverflow.Ellipsis) },
                navigationIcon = {
                    IconButton(onClick = close) {
                        Icon(painterResource(CoreR.drawable.core_ui_ic_back), stringResource(R.string.back))
                    }
                },
                actions = {
                    ScreenReportButton(onReport)
                    OverflowMenu()
                },
            )
        },
    ) { insets ->
        SelectionContainer {
            LazyColumn(state = list, contentPadding = insets) {
                items(quiz.text) { paragraph ->
                    Text(
                        paragraph,
                        Modifier.padding(horizontal = 16.dp, vertical = 8.dp),
                        style = MaterialTheme.typography.bodyLarge,
                    )
                }
            }
        }
    }
}
