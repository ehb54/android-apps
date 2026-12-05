package io.github.ehb54.quiz.ui

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.selection.selectableGroup
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.RadioButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.unit.dp
import io.github.ehb54.quiz.R

/**
 * The languages Quiz speaks, as BCP 47 tags, each named in itself; "" follows
 * the system's language (English where Quiz has no translation for it). German
 * with Sie is German in XF, a private-use region (values-de-rXF).
 */
private val languages = listOf(
    "" to R.string.language_system,
    "de" to R.string.language_de,
    "de-XF" to R.string.language_de_formal,
    "en" to R.string.language_en,
    "es" to R.string.language_es,
    "fr" to R.string.language_fr,
)

/** Picks the app's language; a pick takes effect at once (see ui/Language.kt). */
@Composable
fun LanguageDialog(onDismiss: () -> Unit) {
    val current = currentLanguage()
    val change = rememberLanguageChange()
    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text(stringResource(R.string.language_title)) },
        text = {
            Column(Modifier.selectableGroup()) {
                languages.forEach { (tag, name) ->
                    Row(
                        Modifier
                            .fillMaxWidth()
                            .selectable(selected = tag == current, role = Role.RadioButton) {
                                onDismiss()
                                if (tag != current) change(tag)
                            }
                            .padding(vertical = 12.dp),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        RadioButton(selected = tag == current, onClick = null)
                        Spacer(Modifier.width(16.dp))
                        Text(stringResource(name))
                    }
                }
            }
        },
        confirmButton = { TextButton(onClick = onDismiss) { Text(stringResource(R.string.cancel)) } },
    )
}
