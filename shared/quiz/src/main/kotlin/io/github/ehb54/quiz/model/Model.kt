package io.github.ehb54.quiz.model

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

/** Which side is shown: A -> B shows side A and asks for side B. */
@Serializable
enum class Direction { AToB, BToA }

/**
 * Typed: one card at a time, type the other side. Pick: one card at a time,
 * pick the other side from a few choices. Match: pair up tiles of side A and side B.
 * Speed: picking without end, a level at a time, for speed of recognition.
 */
@Serializable
enum class QuizMode { Typed, Pick, Match, Speed }

/**
 * One card's record for one direction, as in the original quiz program.
 * [rightFirst] counts consecutive first-try rights and drops to 0 on any miss;
 * [wrong] counts misses, capped at [MAX_WRONG], and never decays.
 */
@Serializable
data class Stats(
    val asked: Int = 0,
    val rightFirst: Int = 0,
    val wrong: Int = 0,
) {
    /** A card is learned, and skipped, once its level reaches the quiz threshold. */
    val level: Int get() = rightFirst - wrong

    fun answeredFirstTry() = copy(asked = asked + 1, rightFirst = rightFirst + 1)

    fun answeredAfterMiss() = copy(asked = asked + 1, rightFirst = 0, wrong = minOf(wrong + 1, MAX_WRONG))

    /** Confusion penalty: this card's answer was typed for a different card. */
    fun confused() = copy(rightFirst = 0, wrong = minOf(wrong + 1, MAX_WRONG))

    companion object {
        const val MAX_WRONG = 3

        /** The record of a card never asked; one for all, since most of a card's seven are this. */
        val None = Stats()
    }
}

/**
 * A flash card. Each side is text or, when its media is set, a file in the
 * app's media folder: a picture or a sound ([mediaKind]). A file can only be
 * shown or played, never typed, so typing asks a card only in directions whose
 * answer is text.
 *
 * A side can also carry something shown only once the card is answered, so it
 * never gives the answer away: a side that is a file its text ([a], [b]: the
 * word a sound says or a picture shows), and a side shown as text or a picture
 * a sound ([soundA], [soundB]: the word spoken).
 *
 * A card's [hint] shows only when asked for (Peek), which counts as a miss:
 * in the picture and sound samples, the English of the German word.
 */
@Serializable
data class Card(
    val id: Long,
    val a: String = "",
    val b: String = "",
    // Saved as "imageA" and "imageB": sides held only pictures before sounds came.
    @SerialName("imageA") val mediaA: String? = null,
    @SerialName("imageB") val mediaB: String? = null,
    /** A sound for side A that plays after the answer, when side A is text or a picture. */
    val soundA: String? = null,
    /** The same for side B. */
    val soundB: String? = null,
    val statsAToB: Stats = Stats.None,
    val statsBToA: Stats = Stats.None,
    /** Match mode's own record: recognizing a pair is easier than typing, so it is kept apart. */
    val statsMatch: Stats = Stats.None,
    /** Pick mode's own records, one per direction, kept apart for the same reason. */
    val statsPickAToB: Stats = Stats.None,
    val statsPickBToA: Stats = Stats.None,
    /** Speed mode's own records, one per direction, kept apart since its levels rise in one sitting. */
    val statsSpeedAToB: Stats = Stats.None,
    val statsSpeedBToA: Stats = Stats.None,
    /** Speed mode: the card's latest time to a right first pick, per direction; 0 before the first. */
    val speedMillisAToB: Long = 0,
    val speedMillisBToA: Long = 0,
    /** Shown only on request, at the cost of a miss; blank for none. */
    val hint: String = "",
) {
    fun prompt(direction: Direction) = if (direction == Direction.AToB) a else b

    fun promptMedia(direction: Direction) = if (direction == Direction.AToB) mediaA else mediaB

    fun answer(direction: Direction) = if (direction == Direction.AToB) b else a

    fun answerMedia(direction: Direction) = if (direction == Direction.AToB) mediaB else mediaA

    fun askable(direction: Direction) = answerMedia(direction) == null && answer(direction).isNotBlank()

    /** A side's sound: the side itself, or the one that plays after the answer. */
    fun sound(sideA: Boolean): String? {
        val media = if (sideA) mediaA else mediaB
        return if (isSound(media)) media else if (sideA) soundA else soundB
    }

    /** Whether the card shows more once answered: a file side's text, or a sound for after the answer. */
    fun hasAfter() = (mediaA != null && a.isNotBlank()) || (mediaB != null && b.isNotBlank()) ||
        soundA != null || soundB != null

    /** The sound to play once the card is answered: the answer side's, else the prompt side's. */
    fun afterSound(direction: Direction): String? {
        val answerIsA = direction == Direction.BToA
        return sound(answerIsA) ?: sound(!answerIsA)
    }

    fun stats(direction: Direction) = if (direction == Direction.AToB) statsAToB else statsBToA

    fun withStats(direction: Direction, stats: Stats) =
        if (direction == Direction.AToB) copy(statsAToB = stats) else copy(statsBToA = stats)

    /** Both sides show something (text, a picture or a sound), so the card can be a pair of tiles. */
    fun matchable() = (a.isNotBlank() || mediaA != null) && (b.isNotBlank() || mediaB != null)

    fun pickStats(direction: Direction) = if (direction == Direction.AToB) statsPickAToB else statsPickBToA

    fun withPickStats(direction: Direction, stats: Stats) =
        if (direction == Direction.AToB) copy(statsPickAToB = stats) else copy(statsPickBToA = stats)

    fun speedStats(direction: Direction) = if (direction == Direction.AToB) statsSpeedAToB else statsSpeedBToA

    fun withSpeedStats(direction: Direction, stats: Stats) =
        if (direction == Direction.AToB) copy(statsSpeedAToB = stats) else copy(statsSpeedBToA = stats)

    fun speedMillis(direction: Direction) = if (direction == Direction.AToB) speedMillisAToB else speedMillisBToA

    fun withSpeedMillis(direction: Direction, millis: Long) =
        if (direction == Direction.AToB) copy(speedMillisAToB = millis) else copy(speedMillisBToA = millis)

    /**
     * Whether [mode] can ask this card in [direction]. Typing needs a text answer. Picking
     * (Pick and Speed) and matching need both sides, but the answer can be a picture or a sound, since it is not typed.
     */
    fun canAsk(mode: QuizMode, direction: Direction) =
        if (mode == QuizMode.Typed) askable(direction) else matchable()

    /** This card's level in [mode] and [direction]; Match keeps one record for both ways. */
    fun level(mode: QuizMode, direction: Direction) = when (mode) {
        QuizMode.Typed -> stats(direction).level
        QuizMode.Pick -> pickStats(direction).level
        QuizMode.Match -> statsMatch.level
        QuizMode.Speed -> speedStats(direction).level
    }

    fun withoutStats() = copy(
        statsAToB = Stats.None,
        statsBToA = Stats.None,
        statsMatch = Stats.None,
        statsPickAToB = Stats.None,
        statsPickBToA = Stats.None,
        statsSpeedAToB = Stats.None,
        statsSpeedBToA = Stats.None,
        speedMillisAToB = 0,
        speedMillisBToA = 0,
    )
}

/**
 * How the next session runs; remembered per quiz. Range is 1-based and
 * inclusive. Without a range, a session takes at most [sessionSize] due cards
 * (0 = all), so starting a long quiz by accident is not a 300-card session.
 */
@Serializable
data class QuizSettings(
    val direction: Direction = Direction.AToB,
    val threshold: Int = 1,
    val shuffle: Boolean = true,
    val timerSeconds: Int = 0,
    val rangeFrom: Int? = null,
    val rangeTo: Int? = null,
    val sessionSize: Int = DEFAULT_SESSION_SIZE,
    val mode: QuizMode = QuizMode.Typed,
    /** Match mode: pairs on screen at a time. */
    val blockSize: Int = DEFAULT_BLOCK_SIZE,
    /** Pick and Speed modes: choices per card, the right one included. */
    val choices: Int = DEFAULT_CHOICES,
    /** Speed mode: each level's time limit follows the level before (see engine/Speed.kt). */
    val tighten: Boolean = false,
    /**
     * Type, Pick and Match: a card's sound plays by itself once the card is
     * answered (the whole card after the answer, a pair made). Off, its
     * buttons still play it.
     */
    val soundAfter: Boolean = false,
) {
    val hasRange: Boolean get() = rangeFrom != null || rangeTo != null

    companion object {
        const val DEFAULT_SESSION_SIZE = 20
        const val DEFAULT_BLOCK_SIZE = 6
        const val DEFAULT_CHOICES = 4

        /**
         * The choices of [sessionSize] for a quiz of [cards] cards: 5 to 100 in small
         * steps, then 250 doubling (500, 1000, 2000, ...), as far as they stay below the
         * quiz's size, then 0 (all). A list of any length gets steps all the way up.
         */
        fun sessionSizeSteps(cards: Int): List<Int> {
            val doubling = generateSequence(FIRST_DOUBLING_SIZE) { if (it <= Int.MAX_VALUE / 2) it * 2 else null }
            return (SMALL_SESSION_SIZES.asSequence() + doubling).takeWhile { it < cards }.toList() + 0
        }

        private val SMALL_SESSION_SIZES = listOf(5, 10, 15, 20, 25, 30, 40, 50, 75, 100)
        private const val FIRST_DOUBLING_SIZE = 250
    }
}

/**
 * Where one mode and direction stands: the [cards] it can ask, how many are [due],
 * and the [lowest] level among them (the level every one has reached; null without cards).
 */
data class Progress(val cards: Int, val due: Int, val lowest: Int?)

/**
 * Where speed mode has got to in one direction: the [level] the next run
 * continues at, and the average and median of the level finished before it,
 * which the next level is compared with and its time limit follows (see engine/Speed.kt).
 */
@Serializable
data class SpeedPlace(val level: Int, val averageMillis: Long = 0, val medianMillis: Long = 0)

/**
 * A quiz. [source] and [sourceVersion] are set for quizzes added from the
 * app's samples: which sample (file, and tab for workbooks) and a fingerprint
 * of its contents, so samples are not added twice and updates can be offered.
 */
@Serializable
data class Quiz(
    val id: String,
    val name: String,
    val cards: List<Card> = emptyList(),
    val nextCardId: Long = 1,
    val settings: QuizSettings = QuizSettings(),
    val source: String? = null,
    val sourceVersion: String? = null,
    /**
     * The group the quiz is in, outermost first; empty for the top. Null until it
     * is put somewhere: a sample is then in its sample's group (see engine/Groups.kt).
     */
    val group: List<String>? = null,
    /** Speed mode: where runs have got to, per direction; null before a run's first right pick. */
    val speedAToB: SpeedPlace? = null,
    val speedBToA: SpeedPlace? = null,
    /**
     * A text to read with the quiz, a paragraph each (a tale its questions are on); empty for
     * none. It comes from a workbook tab's third column, and a sample's update replaces it.
     */
    val text: List<String> = emptyList(),
    /** Where reading [text] stopped: the paragraph at the top, from 0. */
    val readAt: Int = 0,
    /** Hearted, to find among the favorites. */
    val favorite: Boolean = false,
    /** When a session of it last started, in milliseconds since 1970; null before the first. */
    val lastPlayed: Long? = null,
) {
    fun card(id: Long) = cards.find { it.id == id }

    fun speedPlace(direction: Direction) = if (direction == Direction.AToB) speedAToB else speedBToA

    fun withSpeedPlace(direction: Direction, place: SpeedPlace?) =
        if (direction == Direction.AToB) copy(speedAToB = place) else copy(speedBToA = place)

    fun addCard(
        a: String,
        b: String,
        mediaA: String? = null,
        mediaB: String? = null,
        soundA: String? = null,
        soundB: String? = null,
        hint: String = "",
    ) = copy(
        cards = cards + Card(nextCardId, a, b, mediaA, mediaB, soundA, soundB, hint = hint),
        nextCardId = nextCardId + 1,
    )

    fun replaceCard(card: Card) = copy(cards = cards.map { if (it.id == card.id) card else it })

    fun removeCard(id: Long) = copy(cards = cards.filterNot { it.id == id })

    /** Whether some card has a sound that [QuizSettings.soundAfter] would play once it is answered. */
    fun hasSoundAfter() = cards.any { it.hasAfter() && it.afterSound(settings.direction) != null }

    fun resetStats() = copy(cards = cards.map { it.withoutStats() }, speedAToB = null, speedBToA = null)

    /** The cards a session draws from: the settings' range, by position in the list. */
    fun cardsInRange(): List<Card> {
        if (cards.isEmpty()) return emptyList()
        val from = (settings.rangeFrom ?: 1).coerceIn(1, cards.size)
        val to = (settings.rangeTo ?: cards.size).coerceIn(from, cards.size)
        return cards.subList(from - 1, to)
    }

    /**
     * Cards below the threshold for [mode] (and [direction], when typed or picked),
     * by default the selected ones. The range applies; the cards-per-session cap does not.
     */
    fun due(mode: QuizMode = settings.mode, direction: Direction = settings.direction): List<Card> =
        askable(mode, direction).filter { isDue(it.level(mode, direction)) }

    /** Whether the selected mode and direction have a card [due]. */
    fun hasDue(): Boolean = cardsInRange().any {
        it.canAsk(settings.mode, settings.direction) && isDue(it.level(settings.mode, settings.direction))
    }

    /** Cards in range that [mode] can ask in [direction]. */
    fun askable(mode: QuizMode = settings.mode, direction: Direction = settings.direction) =
        cardsInRange().filter { it.canAsk(mode, direction) }

    /** Below the threshold; threshold 0 asks every card. */
    private fun isDue(level: Int) = settings.threshold == 0 || level < settings.threshold

    /** A card's level for the selected mode and direction, as the card list shows it. */
    fun level(card: Card) = card.level(settings.mode, settings.direction)

    /** How far [mode] has got in [direction], over the cards [askable] gives. */
    fun progress(mode: QuizMode = settings.mode, direction: Direction = settings.direction): Progress {
        val levels = askable(mode, direction).map { it.level(mode, direction) }
        return Progress(cards = levels.size, due = levels.count(::isDue), lowest = levels.minOrNull())
    }

    /** How many of the [askable] cards are at each level, lowest level first; levels with no cards are left out. */
    fun levels(mode: QuizMode = settings.mode, direction: Direction = settings.direction): Map<Int, Int> =
        askable(mode, direction).groupingBy { it.level(mode, direction) }.eachCount().toSortedMap()

    /**
     * The cards the next session asks: with a range, every due card in it;
     * without one, the first [QuizSettings.sessionSize] due cards in list order.
     */
    fun sessionCards(): List<Card> {
        val due = due()
        return if (settings.hasRange || settings.sessionSize <= 0) due else due.take(settings.sessionSize)
    }

    fun mediaFiles(): Set<String> = buildSet {
        for (card in cards) {
            card.mediaA?.let(::add)
            card.mediaB?.let(::add)
            card.soundA?.let(::add)
            card.soundB?.let(::add)
        }
    }

    /**
     * This quiz with [fresh]'s cards and text, e.g. a newer version of a sample. Keeps
     * the name, settings, the place in the text and statistics of cards whose sides did not change.
     */
    fun replacedBy(fresh: Quiz): Quiz {
        val previous = cards.associateBy { it.contentKey() }
        val replaced = fresh.cards.mapIndexed { index, card ->
            val old = previous[card.contentKey()]
            card.copy(
                id = index + 1L,
                statsAToB = old?.statsAToB ?: Stats.None,
                statsBToA = old?.statsBToA ?: Stats.None,
                statsMatch = old?.statsMatch ?: Stats.None,
                statsPickAToB = old?.statsPickAToB ?: Stats.None,
                statsPickBToA = old?.statsPickBToA ?: Stats.None,
                statsSpeedAToB = old?.statsSpeedAToB ?: Stats.None,
                statsSpeedBToA = old?.statsSpeedBToA ?: Stats.None,
                speedMillisAToB = old?.speedMillisAToB ?: 0,
                speedMillisBToA = old?.speedMillisBToA ?: 0,
            )
        }
        return copy(
            cards = replaced,
            nextCardId = replaced.size + 1L,
            source = fresh.source,
            sourceVersion = fresh.sourceVersion,
            text = fresh.text,
        )
    }
}

/** What a card says; a stored picture (its file name is random) counts only as "a picture". */
private fun Card.contentKey() =
    listOf(mediaA != null, a.takeIf { mediaA == null }, mediaB != null, b.takeIf { mediaB == null })
