package io.github.ehb54.quiz.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.unit.dp
import io.github.ehb54.quiz.R

/**
 * How far a session has got, under its top bar (eb, 2026-12-13): a bar and its
 * percentage, the cards cleared ([cleared], answered right and not asked again)
 * out of the session's [total]. The percentage rounds down, so 100% means done.
 */
@Composable
fun SessionProgress(cleared: Int, total: Int) {
    if (total <= 0) return
    val fraction = (cleared.toFloat() / total).coerceIn(0f, 1f)
    Row(
        Modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp, vertical = 4.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        LinearProgressIndicator(progress = { fraction }, modifier = Modifier.weight(1f))
        Text(stringResource(R.string.progress_percent, (fraction * 100).toInt()), style = MaterialTheme.typography.labelMedium)
    }
}
