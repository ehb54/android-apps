package io.github.ehb54.quiz.ui

import android.app.Activity
import android.content.Context
import android.content.ContextWrapper
import android.content.res.Configuration
import android.content.res.Resources
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.platform.LocalContext
import io.github.ehb54.quiz.data.saveLanguage
import io.github.ehb54.quiz.data.savedLanguage
import java.util.Locale

// The language chosen in the app (⋮, Language) on Android. The desktop has its own
// ui/Language.kt with the same API. Android 9 (the test phone) has no per-app
// language setting, so the app keeps the choice itself, as AppCompat would.

/** The chosen tag, read from the app's files once per process; "" follows the system. */
@Volatile
private var chosen: String? = null

private fun chosenTag(context: Context): String = chosen ?: savedLanguage(context.filesDir).also { chosen = it }

/**
 * [base] with its text in the language chosen in the app. MainActivity wraps its
 * context in it, and the view model takes its messages from it. It also makes
 * that language the default locale, for numbers formatted without a context.
 * A tag with a variant ("de-formal") finds `values-b+de+formal` first, then `values-de`.
 */
fun inAppLanguage(base: Context): Context {
    val tag = chosenTag(base)
    val locale = if (tag.isEmpty()) Resources.getSystem().configuration.locales[0] else Locale.forLanguageTag(tag)
    Locale.setDefault(locale)
    if (tag.isEmpty()) return base
    val config = Configuration(base.resources.configuration)
    config.setLocale(locale)
    return base.createConfigurationContext(config)
}

/** The language chosen in the app, "" for the system's. */
@Composable
fun currentLanguage(): String = chosenTag(LocalContext.current)

/** Saves a language and shows it: the activity starts over in it, and the view model stays. */
@Composable
fun rememberLanguageChange(): (String) -> Unit {
    val context = LocalContext.current
    return remember(context) {
        { tag ->
            saveLanguage(context.filesDir, tag)
            chosen = tag
            context.activity()?.recreate()
        }
    }
}

private tailrec fun Context.activity(): Activity? = when (this) {
    is Activity -> this
    is ContextWrapper -> baseContext.activity()
    else -> null
}
