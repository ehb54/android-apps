package io.github.ehb54.quiz.data

import java.io.File

/*
 * The language chosen in the app (⋮, Language), kept in the app's data folder
 * next to the quizzes, so it follows them to a new phone. It is read before the
 * first screen shows, so it is a file of its own rather than part of a quiz.
 */

private const val LANGUAGE_FILE = "language"

/** The chosen language as a BCP 47 tag ("de", "de-XF" for German with Sie, "fr"), or "" to follow the system. */
fun savedLanguage(root: File): String =
    runCatching { File(root, LANGUAGE_FILE).takeIf { it.isFile }?.readText()?.trim() }.getOrNull().orEmpty()

/** Saves [tag]; "" goes back to the system's language. */
fun saveLanguage(root: File, tag: String) {
    val file = File(root, LANGUAGE_FILE)
    if (tag.isEmpty()) {
        file.delete()
    } else {
        root.mkdirs()
        file.writeText(tag)
    }
}
