package io.github.ehb54.quiz.engine

import io.github.ehb54.quiz.model.Card
import io.github.ehb54.quiz.model.MediaKind
import io.github.ehb54.quiz.model.Quiz
import io.github.ehb54.quiz.model.Stats
import io.github.ehb54.quiz.model.mediaKind
import java.util.concurrent.ConcurrentHashMap

/*
 * Groups: quizzes and samples sit in groups within groups, like files in
 * folders. A group is a path, outermost first (["German", "History"]); the
 * empty path is the top. A group exists as long as something is in it.
 */

/** The word lists of tools/wordlists: their files' names start with the list's name. */
private val wordLists = listOf("Children's books", "Core", "Fairy tales", "Goethe", "History")

/** A German reading level's file, its quizzes or their words: the level is the group. */
private val readingLevel = Regex("German reading (\\d .+?)( words)?")
private val steinerVerses = Regex("Steiner verses \\d .+")
private val steinerVolume = Regex("GA \\d{3}[a-z]? .+")
private val bibleBook = Regex("Bible \\d{2} .+")
private val rosicrucianText = Regex("Rosicrucian \\d{4} .+")

/** Authors with a group of their own, by the name their files start with: "Schure 1889 Great Initiates". Alchemy and the Grail are by many hands. */
private val authors = mapOf(
    "Alchemy" to "Alchemy",
    "Besant" to "Besant",
    "Blavatsky" to "Blavatsky",
    "Bulwer-Lytton" to "Bulwer-Lytton",
    "Grail" to "Grail",
    "Hall" to "Manly P. Hall",
    "Heindel" to "Heindel",
    "Ouspensky" to "Ouspensky",
    "Russell" to "Walter Russell",
    "Schure" to "Schuré",
    "St Germain" to "St. Germain",
    "Three Initiates" to "Three Initiates",
)
private val authorsWork = Regex("(${authors.keys.joinToString("|")}) (\\d{4} .+)")

/** Picture quizzes on a work, by the letters their names start with, as its chapters' quizzes do ("STA 01 ..."). */
private val picturedWorks = mapOf(
    "ATF" to listOf("Alchemy", "1617 Atalanta Fugiens"),
    "SPS" to listOf("Alchemy", "1598 Splendor Solis"),
    "STA" to listOf("Manly P. Hall", "1928 Secret Teachings"),
)
private val workPictures = Regex("(${picturedWorks.keys.joinToString("|")}) pictures \\d .+")
private val medievalText = Regex("Medieval \\d{4} .+")

/** The groups of the files asked for so far: every quiz of a file asks, each time the list is laid out. */
private val sampleGroups = ConcurrentHashMap<String, List<String>>()

/**
 * The group a sample [file] belongs to. The catalog carries it too, so a file
 * this version does not know can still bring its own; this is for the samples
 * added before there were groups, and for building the catalog.
 */
fun sampleGroup(file: String): List<String> = sampleGroups.getOrPut(file) { groupOfSample(file) }

private fun groupOfSample(file: String): List<String> {
    val name = file.substringBeforeLast('.')
    val list = wordLists.firstOrNull { name.startsWith("$it ") }
    return when {
        list != null -> listOf("German", list)
        name == "German starter" -> listOf("German", "Starter")
        // Reading quizzes, all in German, a level each: "German reading 1 Short tales" is in
        // German, Reading, 1 Short tales, and so are the words to learn first, "German reading
        // 1 Short tales words" (listed before it, since files go by name).
        readingLevel.matches(name) -> listOf("German", "Reading", readingLevel.matchEntire(name)!!.groupValues[1])
        // The words of Rudolf Steiner's Seelenkalender and Grundsteinspruch, a quiz a level,
        // commonest first: "Steiner verses 1 Basic words" is in German, Steiner verses.
        steinerVerses.matches(name) -> listOf("German", "Steiner verses")
        name == "French words" -> listOf("French")
        name == "Amino acids" || name == "Chemical symbols" -> listOf("Chemistry")
        // A volume of Rudolf Steiner's complete edition: "GA 013 Occult Science".
        steinerVolume.matches(name) -> listOf("GA", name)
        // Topics gathered from several volumes, one quiz each, after the volumes.
        name == "Steiner topics" -> listOf("GA", "Topics")
        // A book of the Bible, numbered by its place among the 66 so the books keep their
        // order: "Bible 40 Matthew" is in Bible, 40 Matthew.
        bibleBook.matches(name) -> listOf("Bible", name.removePrefix("Bible "))
        // The Rosicrucian texts, by the year of their first print so they keep their order:
        // "Rosicrucian 1614 Fama Fraternitatis" is in Rosicrucian, 1614 Fama Fraternitatis.
        rosicrucianText.matches(name) -> listOf("Rosicrucian", name.removePrefix("Rosicrucian "))
        // An author's works, by the year of their first print (Ouspensky's by that of the
        // translation, some alchemical texts' by that of the manuscript or the collection): "Hall
        // 1928 Secret Teachings" is in Manly P. Hall, 1928 Secret Teachings.
        authorsWork.matches(name) -> authorsWork.matchEntire(name)!!.destructured.let { (author, work) ->
            listOf(authors.getValue(author), work)
        }
        // A work's pictures, a quiz each: "STA pictures 1 Gods" is in Manly P. Hall, 1928 Secret
        // Teachings, after its chapters.
        workPictures.matches(name) -> picturedWorks.getValue(workPictures.matchEntire(name)!!.groupValues[1])
        // Medieval Latin texts, quizzed in English, by the year they were written: "Medieval
        // 1182 Anticlaudianus" is in Medieval, 1182 Anticlaudianus.
        medievalText.matches(name) -> listOf("Medieval", name.removePrefix("Medieval "))
        else -> emptyList()
    }
}

/** The group this sample file is in. */
val SampleFile.path: List<String> get() = group ?: sampleGroup(file)

/** The group this quiz is in: where it was put, else its sample's, else the top. */
val Quiz.path: List<String> get() = group ?: source?.let { sampleGroup(it.substringBefore('#')) }.orEmpty()

fun List<String>.isIn(path: List<String>) = size >= path.size && subList(0, path.size) == path

/** "German / History"; [parseGroup] reads it back. */
fun formatGroup(path: List<String>) = path.joinToString(" / ")

/** A typed group: names between slashes, blank ones left out, so a blank text is the top. */
fun parseGroup(text: String): List<String> =
    text.split('/').map { it.trim().replace(Regex("\\s+"), " ") }.filter { it.isNotEmpty() }

/** A group as its parent lists it: everything below it, and how many groups are directly in it. */
class Folder<T>(val path: List<String>, val items: List<T>, val groups: Int) {
    val name get() = path.last()
}

/** What is in one group: the groups directly in it, by name, and the items of its own, in their order. */
class Level<T>(val folders: List<Folder<T>>, val items: List<T>)

fun <T> level(all: List<T>, path: List<String>, groupOf: (T) -> List<String>): Level<T> {
    val (own, deeper) = all.filter { groupOf(it).isIn(path) }.partition { groupOf(it).size == path.size }
    val folders = deeper.groupBy { groupOf(it).take(path.size + 1) }.map { (folder, items) -> folderOf(folder, items, groupOf) }
    return Level(folders.sortedBy { it.name.lowercase() }, own)
}

private fun <T> folderOf(path: List<String>, items: List<T>, groupOf: (T) -> List<String>) =
    Folder(path, items, items.mapNotNull { groupOf(it).getOrNull(path.size) }.distinct().size)

/** [path], or the nearest group around it that still has something in it. */
fun <T> existing(all: List<T>, path: List<String>, groupOf: (T) -> List<String>): List<String> =
    generateSequence(path) { it.dropLast(1) }.first { p -> p.isEmpty() || all.any { groupOf(it).isIn(p) } }

/** Every group on [paths], and the groups around them, by name. */
fun allGroups(paths: Collection<List<String>>): List<List<String>> =
    paths.flatMap { path -> (1..path.size).map(path::take) }.distinct().sortedBy { formatGroup(it).lowercase() }

/**
 * What narrows the flat view of quizzes or samples. Favorites and Recent are for
 * quizzes only (Recent also lists them by when they were last played), NotAdded
 * and Update for samples only.
 */
enum class Filter { Pictures, Sounds, Due, Started, Favorites, Recent, NotAdded, Update }

/**
 * What names and groups are searched as, kept for the next search: making it takes
 * most of a search's time, and a search is made for every letter typed.
 */
class SearchTexts {
    private val names = HashMap<String, String>()
    private val paths = HashMap<List<String>, String>()

    internal fun of(name: String) = names.getOrPut(name) { searchForm(name) }

    internal fun of(path: List<String>) = paths.getOrPut(path) { searchForm(path.joinToString(" ")) }
}

/** A search of names in their groups for every word of [query], whatever the case, accents or order. */
class NameSearch(query: String, private val texts: SearchTexts = SearchTexts()) {
    private val words = searchForm(query).split(' ').filter { it.isNotEmpty() }

    /** Whether every word is in [name] or its group's [path]. */
    fun finds(name: String, path: List<String>): Boolean {
        if (words.isEmpty()) return true
        val inName = texts.of(name)
        val inPath = texts.of(path)
        return words.all { it in inName || it in inPath }
    }
}

/**
 * The hearted groups ([favorites]) that the flat view of the group [path] lists above
 * the quizzes with [Filter.Favorites], by name: those inside it that [search] finds,
 * each with a quiz that passes the other [filters].
 */
fun favoriteFolders(
    quizzes: List<Quiz>,
    favorites: Set<List<String>>,
    path: List<String>,
    search: NameSearch,
    filters: Set<Filter>,
): List<Folder<Quiz>> {
    if (Filter.Favorites !in filters) return emptyList()
    val others = filters - Filter.Favorites
    return favorites.filter { it.size > path.size && it.isIn(path) && search.finds(it.last(), it.dropLast(1)) }
        .map { group -> folderOf(group, quizzes.filter { it.path.isIn(group) }) { it.path } }
        .filter { folder -> folder.items.any { quiz -> others.all(quiz::passes) } }
        .sortedBy { it.name.lowercase() }
}

/** Those of the [favorites] that still have a quiz in them: a group's heart goes when the group does. */
fun existingFavorites(quizzes: List<Quiz>, favorites: Set<List<String>>): Set<List<String>> =
    favorites.filterTo(LinkedHashSet()) { group -> quizzes.any { it.path.isIn(group) } }

/**
 * Whether every word of [query] is in this card's text, either side or its hint
 * (a quiz page's search), whatever the case, accents or order. Pictures and
 * sounds count only by the text a side has with them.
 */
fun Card.matchesQuery(query: String): Boolean {
    val text = searchForm(listOf(a, b, hint).joinToString(" "))
    return searchForm(query).split(' ').all { it in text }
}

private val notSearched = Regex("[^\\p{L}\\p{N}]+")

/** Letters and digits only, one space between words, as [normalizeAnswer] compares them ("Children's" -> "childrens"). */
private fun searchForm(text: String) =
    normalizeAnswer(text).replace("'", "").replace(notSearched, " ").trim()

/** Whether this quiz passes [filter]. The filters for samples let every quiz pass. */
fun Quiz.passes(filter: Filter): Boolean = when (filter) {
    Filter.Pictures -> cards.any { card -> card.files().any { mediaKind(it) == MediaKind.Picture } }
    Filter.Sounds -> cards.any { card -> card.files().any { mediaKind(it) == MediaKind.Sound } }
    Filter.Due -> hasDue()
    Filter.Started -> cards.any { card -> card.allStats().any { it.asked > 0 } }
    Filter.Favorites -> favorite
    Filter.Recent -> lastPlayed != null
    Filter.NotAdded, Filter.Update -> true
}

/** [quizzes] as the flat view lists them: by name, or with [Filter.Recent] the last played first. */
fun inListOrder(quizzes: List<Quiz>, filters: Set<Filter>): List<Quiz> =
    if (Filter.Recent in filters) quizzes.sortedByDescending { it.lastPlayed ?: 0 } else quizzes

/** Whether this sample, added as [added] or not at all, passes [filter]. The filters for quizzes let every sample pass. */
fun SampleEntry.passes(filter: Filter, added: Quiz?): Boolean = when (filter) {
    Filter.Pictures -> pictures > 0
    Filter.Sounds -> sounds > 0
    Filter.NotAdded -> sampleStatus(this, added) == SampleStatus.NotAdded
    Filter.Update -> sampleStatus(this, added) == SampleStatus.UpdateAvailable
    Filter.Due, Filter.Started, Filter.Favorites, Filter.Recent -> true
}

private fun Card.files(): List<String> = listOfNotNull(mediaA, mediaB, soundA, soundB)

private fun Card.allStats(): List<Stats> =
    listOf(statsAToB, statsBToA, statsMatch, statsPickAToB, statsPickBToA, statsSpeedAToB, statsSpeedBToA)
