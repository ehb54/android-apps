package io.github.ehb54.quiz.ui

import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import java.awt.HeadlessException
import java.awt.Toolkit
import java.awt.datatransfer.StringSelection

// The desktop's version of the Android app's ui/Clipboard.kt, with the same API.

/** What puts a text on the system clipboard. A machine with no screen (a build host) has none, and copies nothing. */
@Composable
fun rememberCopyText(): (String) -> Unit = remember {
    { text ->
        try {
            Toolkit.getDefaultToolkit().systemClipboard.setContents(StringSelection(text), null)
        } catch (e: HeadlessException) {
            // Nothing to copy to.
        }
    }
}
