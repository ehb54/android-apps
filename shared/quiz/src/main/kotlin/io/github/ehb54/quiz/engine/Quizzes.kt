package io.github.ehb54.quiz.engine

import io.github.ehb54.quiz.model.Quiz

/**
 * Every quiz, by name whatever the case, found by its id or its sample without
 * walking the list: with all the samples added there are thousands. It never
 * changes; [plus], [with] and [without] give a new list that shares its quizzes and,
 * when none of them moved, its indexes, so a change costs no more than a copy of the list.
 */
class Quizzes private constructor(
    private val entries: List<Entry>,
    private val ids: Lazy<Map<String, Int>>,
    private val sources: Lazy<Map<String, Int>>,
) : AbstractList<Quiz>(), RandomAccess {
    /** A quiz and what it is sorted by, kept so that sorting again need not make it again. */
    private class Entry(val quiz: Quiz, val key: String = quiz.name.lowercase())

    private constructor(entries: List<Entry>) : this(
        entries,
        lazy { entries.indices.associateBy { entries[it].quiz.id } },
        // The first of a sample's quizzes, should there be two.
        lazy { entries.indices.reversed().filter { entries[it].quiz.source != null }.associateBy { entries[it].quiz.source!! } },
    )

    constructor(quizzes: Collection<Quiz> = emptyList()) : this(quizzes.map { Entry(it) }.sortedBy { it.key })

    override val size get() = entries.size

    override fun get(index: Int) = entries[index].quiz

    /** The quiz with this id. */
    fun quiz(id: String): Quiz? = ids.value[id]?.let(::get)

    /** The quiz added from the sample [source]. */
    fun from(source: String): Quiz? = sources.value[source]?.let(::get)

    /** With [added] too, each in its place. */
    operator fun plus(added: Collection<Quiz>) = Quizzes((entries + added.map { Entry(it) }).sortedBy { it.key })

    /** With [quiz] in place of the one with its id; the same list when there is none. */
    fun with(quiz: Quiz): Quizzes {
        val index = ids.value[quiz.id] ?: return this
        val old = entries[index]
        val renamed = old.quiz.name != quiz.name
        val changed = entries.toMutableList().also { it[index] = if (renamed) Entry(quiz) else Entry(quiz, old.key) }
        return when {
            renamed -> Quizzes(changed.sortedBy { it.key })
            old.quiz.source != quiz.source -> Quizzes(changed)
            else -> Quizzes(changed, ids, sources)
        }
    }

    /** Without the quizzes with these [ids]. */
    fun without(ids: Set<String>) = Quizzes(entries.filterNot { it.quiz.id in ids })
}
