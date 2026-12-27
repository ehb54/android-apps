package io.github.ehb54.quiz.data

import io.github.ehb54.quiz.engine.MatchSession
import io.github.ehb54.quiz.engine.Quizzes
import io.github.ehb54.quiz.engine.Session
import io.github.ehb54.quiz.model.Quiz
import kotlinx.serialization.builtins.ListSerializer
import kotlinx.serialization.builtins.SetSerializer
import kotlinx.serialization.builtins.serializer
import kotlinx.serialization.json.Json
import java.io.File
import java.nio.file.Files
import java.nio.file.StandardCopyOption
import java.util.stream.Collectors

/**
 * Keeps quizzes as one JSON file each, the running session, and the card
 * pictures, all under [root] (the app's private files folder). Every write
 * goes to a temporary file first and is then renamed into place, so a crash
 * mid-write never leaves a half-written quiz.
 */
class QuizStore(root: File) {
    private val quizDir = File(root, "quizzes")
    private val sessionFile = File(root, "session.json")
    private val matchFile = File(root, "match.json")
    /** Issue reports not sent yet (see Reports.kt). */
    private val reportsFile = File(root, "reports.json")
    /** The hearted groups; a quiz's heart is in the quiz. */
    private val favoriteGroupsFile = File(root, "favorite-groups.json")
    /** Card pictures and sounds. The folder is named for pictures, which came first. */
    val mediaDir = File(root, "images")

    private val json = Json { ignoreUnknownKeys = true }
    private val groupPaths = SetSerializer(ListSerializer(String.serializer()))

    class Loaded(val quizzes: Quizzes, val unreadable: List<File>)

    /** Every quiz, read on all the processor's cores: with all the samples added there are thousands. */
    fun loadQuizzes(): Loaded {
        val files = quizDir.listFiles { file -> file.name.endsWith(".json") }.orEmpty().asList()
        val read = files.parallelStream()
            .map { file -> file to runCatching { json.decodeFromString(Quiz.serializer(), file.readText()) } }
            .collect(Collectors.toList())
        return Loaded(
            Quizzes(read.mapNotNull { (_, quiz) -> quiz.getOrNull() }),
            read.filter { (_, quiz) -> quiz.isFailure }.map { (file, _) -> file },
        )
    }

    fun saveQuiz(quiz: Quiz) =
        writeAtomically(File(quizDir, "${quiz.id}.json"), json.encodeToString(Quiz.serializer(), quiz))

    fun deleteQuiz(id: String) {
        File(quizDir, "$id.json").delete()
    }

    fun loadSession(): Session? {
        if (!sessionFile.exists()) return null
        return runCatching { json.decodeFromString(Session.serializer(), sessionFile.readText()) }.getOrNull()
    }

    fun saveSession(session: Session?) {
        if (session == null) {
            sessionFile.delete()
        } else {
            writeAtomically(sessionFile, json.encodeToString(Session.serializer(), session))
        }
    }

    /** The running match session, kept apart from a typed one (at most one of the two runs). */
    fun loadMatch(): MatchSession? {
        if (!matchFile.exists()) return null
        return runCatching { json.decodeFromString(MatchSession.serializer(), matchFile.readText()) }.getOrNull()
    }

    fun saveMatch(match: MatchSession?) {
        if (match == null) {
            matchFile.delete()
        } else {
            writeAtomically(matchFile, json.encodeToString(MatchSession.serializer(), match))
        }
    }

    /** Reports waiting to be sent, oldest first. */
    fun loadReports(): List<Report> {
        if (!reportsFile.exists()) return emptyList()
        return runCatching { json.decodeFromString(ListSerializer(Report.serializer()), reportsFile.readText()) }
            .getOrDefault(emptyList())
    }

    fun saveReports(reports: List<Report>) {
        if (reports.isEmpty()) {
            reportsFile.delete()
        } else {
            writeAtomically(reportsFile, json.encodeToString(ListSerializer(Report.serializer()), reports))
        }
    }

    /** The groups with a heart, each a path (see engine/Groups.kt). */
    fun loadFavoriteGroups(): Set<List<String>> {
        if (!favoriteGroupsFile.exists()) return emptySet()
        return runCatching { json.decodeFromString(groupPaths, favoriteGroupsFile.readText()) }.getOrDefault(emptySet())
    }

    fun saveFavoriteGroups(groups: Set<List<String>>) {
        if (groups.isEmpty()) {
            favoriteGroupsFile.delete()
        } else {
            writeAtomically(favoriteGroupsFile, json.encodeToString(groupPaths, groups))
        }
    }

    fun mediaFile(name: String) = File(mediaDir, name)

    fun deleteMedia(names: Collection<String>) {
        names.forEach { mediaFile(it).delete() }
    }

    /** Deletes pictures and sounds no card uses (left by a cancelled edit). Only call when every quiz loaded. */
    fun removeUnusedMedia(used: Set<String>) {
        mediaDir.listFiles().orEmpty().filter { it.name !in used }.forEach { it.delete() }
    }

    private fun writeAtomically(target: File, text: String) {
        target.parentFile?.mkdirs()
        val temporary = File(target.parentFile, "${target.name}.tmp")
        temporary.writeText(text)
        Files.move(
            temporary.toPath(),
            target.toPath(),
            StandardCopyOption.ATOMIC_MOVE,
            StandardCopyOption.REPLACE_EXISTING,
        )
    }
}
