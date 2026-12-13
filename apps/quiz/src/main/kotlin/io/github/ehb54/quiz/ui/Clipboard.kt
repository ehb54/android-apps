package io.github.ehb54.quiz.ui

import android.content.ClipData
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.ui.platform.ClipEntry
import androidx.compose.ui.platform.LocalClipboard
import androidx.compose.ui.res.stringResource
import io.github.ehb54.quiz.R
import kotlinx.coroutines.launch

/**
 * What puts a text on the system clipboard, as plain text labeled with the app's
 * name. The desktop app has its own version of this file.
 */
@Composable
fun rememberCopyText(): (String) -> Unit {
    val clipboard = LocalClipboard.current
    val scope = rememberCoroutineScope()
    val label = stringResource(R.string.app_name)
    return remember(clipboard, scope, label) {
        { text -> scope.launch { clipboard.setClipEntry(ClipEntry(ClipData.newPlainText(label, text))) } }
    }
}
