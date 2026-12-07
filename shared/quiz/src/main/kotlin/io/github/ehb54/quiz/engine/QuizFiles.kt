package io.github.ehb54.quiz.engine

import io.github.ehb54.quiz.model.Quiz
import io.github.ehb54.quiz.model.isSound
import io.github.ehb54.quiz.model.mediaKind
import java.io.File
import java.io.IOException
import java.io.InputStream
import java.io.OutputStream
import java.util.zip.ZipEntry
import java.util.zip.ZipInputStream
import java.util.zip.ZipOutputStream

/**
 * Quiz files, in the original program's export format (.qzx): plain text,
 * one line for side A, then one line for side B, card after card.
 *
 * Cards with pictures or sounds travel as a .zip holding one .qzx file and
 * those files. A side written "!name.png" is the picture of that name and
 * "!name.mp3" the sound, by the file's extension (the original used a leading
 * "!" for sides that ran a program to show a molecule). What a side shows only
 * after the answer follows, and a card's hint ends a line (see [parseSide]).
 * The quiz's text to read, if it has one, is a .txt file of the .qzx file's
 * name next to it, a paragraph after each blank line (see [parseText]).
 */
data class QzxCard(val a: String, val b: String)

const val MEDIA_MARK = "!"

/** Starts a card's hint at the end of a side in a zip: "!hand.webp ?hand". */
const val HINT_MARK = "?"

/**
 * One side of a card in a zip: its text, its picture or sound ([file]), a
 * [sound] for after the answer, and the card's [hint] when it ends this side.
 */
data class QzxSide(val text: String, val file: String? = null, val sound: String? = null, val hint: String? = null)

/**
 * Reads one side of a card in a zip whose files are [files]. "!name" is the
 * file of that name; text after it is that file's text, shown after the answer
 * ("!hand.webp die Hand"). A side shown as text or a picture may end with a
 * sound for after the answer ("die Hand !hand.mp3", "!hand.webp die Hand
 * !hand.mp3"). Names are matched against the zip's files, so they may hold
 * spaces; a "!name" the zip lacks stays text. Last of all, a side may end
 * with the card's hint, shown only on request: " ?" and the hint, which starts
 * with a non-space ("!hand.webp ?hand", "!hand.mp3 die Hand ?hand").
 */
fun parseSide(side: String, files: Set<String>): QzxSide {
    // The first " ?x", or a "?x" starting the side, begins the hint.
    val spacedSide = " $side"
    val hintAt = (0 until spacedSide.length - 2).firstOrNull {
        spacedSide.startsWith(" $HINT_MARK", it) && !spacedSide[it + 2].isWhitespace()
    }
    if (hintAt != null) {
        val hint = spacedSide.substring(hintAt + 2).trim()
        return parseSide(spacedSide.substring(0, hintAt).trim(), files).copy(hint = hint)
    }
    var text = side
    var file: String? = null
    if (side.startsWith(MEDIA_MARK)) {
        val body = side.removePrefix(MEDIA_MARK)
        val ends = body.indices.filter { body[it] == ' ' } + body.length
        file = ends.map { body.substring(0, it) }.firstOrNull { it in files && mediaKind(it) != null }
        if (file != null) text = body.removePrefix(file).trim()
    }
    if (file != null && isSound(file)) return QzxSide(text, file)
    // A last " !name" that is a sound in the zip; " " first, so a side holding only "!name.mp3" after its file counts.
    val spaced = " $text"
    val at = spaced.indices.firstOrNull { i ->
        spaced.startsWith(" $MEDIA_MARK", i) && spaced.substring(i + 2).let { it in files && isSound(it) }
    } ?: return QzxSide(text, file)
    return QzxSide(spaced.substring(0, at).trim(), file, spaced.substring(at + 2))
}

/** One side as [parseSide] reads it. */
fun formatSide(side: QzxSide): String = listOfNotNull(
    side.file?.let { MEDIA_MARK + it },
    side.text.takeIf { it.isNotBlank() || side.file == null }?.let(::oneLine),
    side.sound?.takeIf { !isSound(side.file) }?.let { MEDIA_MARK + it },
    side.hint?.takeIf { it.isNotBlank() }?.let { HINT_MARK + oneLine(it).trim() },
).filter { it.isNotEmpty() }.joinToString(" ")

/** Upper bound on what a zip import may unpack, against zip bombs. */
const val MAX_IMPORT_BYTES = 256L * 1024 * 1024

fun parseQzx(text: String): List<QzxCard> {
    // A final newline ends the last line rather than starting an empty one; a
    // side A left without its side B is dropped, as the original import did.
    val lines = text.removePrefix("\uFEFF").removeSuffix("\n").split('\n').map { it.removeSuffix("\r") }
    return lines.chunked(2)
        .filter { it.size == 2 && (it[0].isNotBlank() || it[1].isNotBlank()) }
        .map { QzxCard(it[0], it[1]) }
}

fun formatQzx(cards: List<QzxCard>): String =
    cards.joinToString("") { "${oneLine(it.a)}\n${oneLine(it.b)}\n" }

private fun oneLine(text: String) = text.replace(Regex("[\r\n]+"), " ")

/**
 * A quiz's text to read from a .txt file: paragraphs separated by blank lines.
 * A paragraph's own line breaks and runs of spaces become one space, so text
 * wrapped by an editor reads as written.
 */
fun parseText(text: String): List<String> =
    text.removePrefix("\uFEFF").split(Regex("\r?\n[ \t]*\r?\n"))
        .map { it.replace(Regex("\\s+"), " ").trim() }
        .filter { it.isNotEmpty() }

/** A quiz's text as [parseText] reads it, a blank line between paragraphs. */
fun formatText(paragraphs: List<String>): String =
    paragraphs.map { it.replace(Regex("\\s+"), " ").trim() }.filter { it.isNotEmpty() }
        .joinToString("") { "$it\n\n" }.removeSuffix("\n")

/**
 * Whether [quiz] exports as a zip rather than plain .qzx, which has no room for
 * pictures, sounds, hints or a text.
 */
fun exportsAsZip(quiz: Quiz): Boolean =
    quiz.mediaFiles().isNotEmpty() || quiz.cards.any { it.hint.isNotBlank() } || quiz.text.isNotEmpty()

class QuizBundle(val qzx: String, val files: Map<String, ByteArray>, val text: List<String> = emptyList())

fun isZip(bytes: ByteArray) =
    bytes.size >= 4 && bytes[0] == 'P'.code.toByte() && bytes[1] == 'K'.code.toByte() &&
        bytes[2] == 3.toByte() && bytes[3] == 4.toByte()

/** Every file in a zip, by its path inside the zip, refusing more than [maxBytes] in total. */
fun unzip(input: InputStream, maxBytes: Long = MAX_IMPORT_BYTES): Map<String, ByteArray> {
    val entries = linkedMapOf<String, ByteArray>()
    var budget = maxBytes
    ZipInputStream(input).use { zip ->
        while (true) {
            val entry = zip.nextEntry ?: break
            if (entry.isDirectory) continue
            val bytes = readLimited(zip, budget)
            budget -= bytes.size
            entries[entry.name] = bytes
        }
    }
    return entries
}

/**
 * The first .qzx file, the text in the .txt file of its name beside it, and
 * every picture and sound among unzipped [entries], keyed by file name without folders.
 */
fun quizBundle(entries: Map<String, ByteArray>): QuizBundle {
    var qzx: String? = null
    var qzxPath = ""
    val files = mutableMapOf<String, ByteArray>()
    for ((path, bytes) in entries) {
        val name = path.substringAfterLast('/')
        if (name.startsWith(".")) continue
        val extension = name.substringAfterLast('.', "").lowercase()
        if (extension == "qzx" && qzx == null) {
            qzx = bytes.toString(Charsets.UTF_8)
            qzxPath = path
        } else if (mediaKind(name) != null) {
            files[name] = bytes
        }
    }
    val text = entries[qzxPath.substringBeforeLast('.') + ".txt"]?.toString(Charsets.UTF_8)
    return QuizBundle(qzx ?: throw IOException("no .qzx file in the zip"), files, text?.let(::parseText).orEmpty())
}

fun readZip(input: InputStream, maxBytes: Long = MAX_IMPORT_BYTES) = quizBundle(unzip(input, maxBytes))

/** Reads all of [input], refusing more than [budget] bytes. */
fun readLimited(input: InputStream, budget: Long = MAX_IMPORT_BYTES): ByteArray {
    val buffer = java.io.ByteArrayOutputStream()
    val chunk = ByteArray(64 * 1024)
    var total = 0L
    while (true) {
        val n = input.read(chunk)
        if (n < 0) break
        total += n
        if (total > budget) throw IOException("more than $MAX_IMPORT_BYTES bytes")
        buffer.write(chunk, 0, n)
    }
    return buffer.toByteArray()
}

/**
 * Writes a zip with [name].qzx, the given pictures and sounds (zip entry name to
 * file) and, if there is one, the quiz's [text] as [name].txt.
 */
fun writeZip(
    output: OutputStream,
    name: String,
    qzx: String,
    files: Map<String, File>,
    text: List<String> = emptyList(),
) {
    ZipOutputStream(output).use { zip ->
        zip.putNextEntry(ZipEntry("$name.qzx"))
        zip.write(qzx.toByteArray(Charsets.UTF_8))
        zip.closeEntry()
        if (text.isNotEmpty()) {
            zip.putNextEntry(ZipEntry("$name.txt"))
            zip.write(formatText(text).toByteArray(Charsets.UTF_8))
            zip.closeEntry()
        }
        for ((entryName, file) in files) {
            zip.putNextEntry(ZipEntry(entryName))
            file.inputStream().use { it.copyTo(zip) }
            zip.closeEntry()
        }
    }
}
