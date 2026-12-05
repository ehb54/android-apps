package io.github.ehb54.quiz.ui

import androidx.compose.runtime.Composable
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import io.github.ehb54.core.desktop.Context
import io.github.ehb54.core.desktop.LocalContext
import io.github.ehb54.quiz.data.saveLanguage
import io.github.ehb54.quiz.data.savedLanguage
import java.io.File
import java.util.Locale

// The desktop's version of the Android app's ui/Language.kt, with the same API, plus
// what Main.kt needs. Text on the desktop follows the default locale (core/desktop's
// Resources), so choosing a language sets it, and the screens are composed afresh.

/** The computer's own language, from before the app changed the default. */
private val systemLocale: Locale = Locale.getDefault()

/** The language chosen in the app, "" for the system's. */
private val chosen = mutableStateOf("")

private fun useLanguage(tag: String) {
    Locale.setDefault(if (tag.isEmpty()) systemLocale else Locale.forLanguageTag(tag))
    chosen.value = tag
}

/** Makes the language saved in [dir] (the app's data folder) the default, before any text is read. */
fun applySavedLanguage(dir: File) = useLanguage(savedLanguage(dir))

/** On the desktop every context is already in the chosen language: it is the default locale. */
fun inAppLanguage(base: Context): Context = base

@Composable
fun currentLanguage(): String = chosen.value

/** Saves a language and shows it at once (through [InAppLanguage]). */
@Composable
fun rememberLanguageChange(): (String) -> Unit {
    val context = LocalContext.current
    return remember(context) {
        { tag ->
            saveLanguage(context.filesDir, tag)
            useLanguage(tag)
        }
    }
}

/**
 * [content], composed afresh when the language changes: desktop text is read
 * as plain values, not state, so only a new composition shows the new language.
 * The view model belongs outside, so the quizzes and a running session stay.
 */
@Composable
fun InAppLanguage(content: @Composable () -> Unit) {
    key(chosen.value) { content() }
}
