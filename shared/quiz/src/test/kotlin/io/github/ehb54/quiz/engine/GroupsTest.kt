package io.github.ehb54.quiz.engine

import io.github.ehb54.quiz.model.Card
import io.github.ehb54.quiz.model.Quiz
import io.github.ehb54.quiz.model.QuizMode
import io.github.ehb54.quiz.model.QuizSettings
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class GroupsTest {
    private fun quiz(name: String, vararg group: String) = Quiz(name, name, group = group.toList())

    @Test
    fun samplesHaveTheirGroups() {
        assertEquals(listOf("German", "History"), sampleGroup("History nouns.xlsx"))
        assertEquals(listOf("German", "Children's books"), sampleGroup("Children's books verb pictures ERNIE.zip"))
        assertEquals(listOf("German", "Starter"), sampleGroup("German starter.xlsx"))
        assertEquals(listOf("German", "Reading", "1 Short tales"), sampleGroup("German reading 1 Short tales.xlsx"))
        assertEquals("its words", listOf("German", "Reading", "1 Short tales"), sampleGroup("German reading 1 Short tales words.xlsx"))
        assertEquals(listOf("German", "Steiner verses"), sampleGroup("Steiner verses 1 Basic words.zip"))
        assertEquals(listOf("GA", "GA 013 Occult Science"), sampleGroup("GA 013 Occult Science.xlsx"))
        assertEquals(listOf("GA", "Topics"), sampleGroup("Steiner topics.xlsx"))
        assertEquals(listOf("Bible", "40 Matthew"), sampleGroup("Bible 40 Matthew.xlsx"))
        assertEquals(listOf("Rosicrucian", "1616 Chymical Wedding"), sampleGroup("Rosicrucian 1616 Chymical Wedding.xlsx"))
        assertEquals(listOf("Blavatsky", "1888 Secret Doctrine"), sampleGroup("Blavatsky 1888 Secret Doctrine.xlsx"))
        assertEquals(listOf("Manly P. Hall", "1928 Secret Teachings"), sampleGroup("Hall 1928 Secret Teachings.xlsx"))
        assertEquals("its pictures", listOf("Manly P. Hall", "1928 Secret Teachings"), sampleGroup("STA pictures 1 Gods.zip"))
        assertEquals(listOf("Manly P. Hall", "1923 Lost Keys of Masonry"), sampleGroup("Hall 1923 Lost Keys of Masonry.xlsx"))
        assertEquals(listOf("Schuré", "1889 Great Initiates"), sampleGroup("Schure 1889 Great Initiates.xlsx"))
        assertEquals(listOf("Besant", "1901 Esoteric Christianity"), sampleGroup("Besant 1901 Esoteric Christianity.xlsx"))
        assertEquals(listOf("Three Initiates", "1908 Kybalion"), sampleGroup("Three Initiates 1908 Kybalion.xlsx"))
        assertEquals(listOf("Heindel", "1909 Cosmo-Conception"), sampleGroup("Heindel 1909 Cosmo-Conception.xlsx"))
        assertEquals(listOf("Ouspensky", "1920 Tertium Organum"), sampleGroup("Ouspensky 1920 Tertium Organum.xlsx"))
        assertEquals(listOf("Walter Russell", "1926 Universal One"), sampleGroup("Russell 1926 Universal One.xlsx"))
        assertEquals(listOf("Medieval", "1182 Anticlaudianus"), sampleGroup("Medieval 1182 Anticlaudianus.xlsx"))
        assertEquals(listOf("Chemistry"), sampleGroup("Amino acids.qzx"))
        assertEquals(emptyList<String>(), sampleGroup("Shapes.zip"))
        assertEquals("a name that only starts alike", emptyList<String>(), sampleGroup("Corelli.zip"))
        assertEquals(listOf("Alchemy", "1678 Hermetic Museum"), sampleGroup("Alchemy 1678 Hermetic Museum.xlsx"))
        assertEquals(listOf("Alchemy", "1612 Flamel's Figures"), sampleGroup("Alchemy 1612 Flamel's Figures.xlsx"))
        assertEquals(listOf("Alchemy", "1617 Atalanta Fugiens"), sampleGroup("ATF pictures 2 Emblems 26 to 50.zip"))
        assertEquals(listOf("Alchemy", "1598 Splendor Solis"), sampleGroup("SPS pictures 1 The 22 paintings.zip"))
        assertEquals(listOf("Bulwer-Lytton", "1842 Zanoni"), sampleGroup("Bulwer-Lytton 1842 Zanoni.xlsx"))
        assertEquals(listOf("St. Germain", "1933 Most Holy Trinosophia"), sampleGroup("St Germain 1933 Most Holy Trinosophia.xlsx"))
        assertEquals(listOf("Grail", "1485 Malory's Grail Quest"), sampleGroup("Grail 1485 Malory's Grail Quest.xlsx"))
        assertEquals("an author without a year", emptyList<String>(), sampleGroup("Hall of fame.zip"))
    }

    @Test
    fun aQuizIsInItsSamplesGroupUntilItIsMoved() {
        val sample = Quiz("q", "History nouns", source = "History nouns.xlsx#History nouns")
        assertEquals(listOf("German", "History"), sample.path)
        assertEquals(listOf("Mine"), sample.copy(group = listOf("Mine")).path)
        assertEquals("moved to the top", emptyList<String>(), sample.copy(group = emptyList()).path)
        assertEquals("its own quiz", emptyList<String>(), Quiz("q", "My words").path)
        assertEquals("an update keeps it there", listOf("Mine"), sample.copy(group = listOf("Mine")).replacedBy(sample).path)
    }

    @Test
    fun aLevelListsItsGroupsAndItsOwnQuizzes() {
        val quizzes = listOf(
            quiz("nouns", "German", "History"),
            quiz("verbs", "German", "History"),
            quiz("words", "German", "goethe"),
            quiz("numbers", "German"),
            quiz("mine"),
            quiz("chapter", "GA", "GA 013"),
        )
        val top = level(quizzes, emptyList()) { it.path }
        assertEquals(listOf("GA", "German"), top.folders.map { it.name })
        assertEquals(listOf(1, 4), top.folders.map { it.items.size })
        assertEquals(listOf(1, 2), top.folders.map { it.groups })
        assertEquals(listOf("mine"), top.items.map { it.name })

        val german = level(quizzes, listOf("German")) { it.path }
        assertEquals("by name, whatever the case", listOf("goethe", "History"), german.folders.map { it.name })
        assertEquals(listOf("German", "History"), german.folders[1].path)
        assertEquals(listOf("numbers"), german.items.map { it.name })

        assertEquals(listOf("nouns", "verbs"), level(quizzes, listOf("German", "History")) { it.path }.items.map { it.name })
    }

    @Test
    fun anEmptiedGroupGivesWayToTheOneAroundIt() {
        val quizzes = listOf(quiz("numbers", "German"))
        assertEquals(listOf("German"), existing(quizzes, listOf("German", "History")) { it.path })
        assertEquals(emptyList<String>(), existing(quizzes, listOf("GA", "GA 013")) { it.path })
        assertEquals(emptyList<String>(), existing(emptyList<Quiz>(), listOf("GA")) { it.path })
    }

    @Test
    fun groupsAreTypedWithSlashes() {
        assertEquals(listOf("German", "My words"), parseGroup(" German /  My  words / "))
        assertEquals(emptyList<String>(), parseGroup("  "))
        assertEquals(listOf("A", "B"), parseGroup(formatGroup(listOf("A", "B"))))
    }

    @Test
    fun everyGroupIsListedOnce() {
        val paths = listOf(listOf("German", "History"), emptyList(), listOf("German", "Core"), listOf("GA"))
        val expected = listOf(listOf("GA"), listOf("German"), listOf("German", "Core"), listOf("German", "History"))
        assertEquals(expected, allGroups(paths))
    }

    @Test
    fun aSearchFindsEveryWordInTheNameOrTheGroup() {
        val path = listOf("German", "Children's books")
        assertTrue(NameSearch("nouns").finds("Children's books nouns", path))
        assertTrue("any order, any case", NameSearch("NOUNS childrens").finds("Children's books nouns", path))
        assertTrue("the group counts", NameSearch("german nouns").finds("Children's books nouns", path))
        assertTrue("part of a word", NameSearch("pict").finds("Core pictures", path))
        assertTrue("a blank search finds all", NameSearch("  ").finds("Core pictures", path))
        assertTrue("umlauts as typed without them", NameSearch("fuesse").finds("Füße", emptyList()))
        assertFalse(NameSearch("german verbs").finds("Children's books nouns", path))
    }

    @Test
    fun aCardSearchLooksAtBothSidesAndTheHint() {
        val card = Card(1, a = "der Fingerhut", b = "thimble", hint = "for sewing")
        assertTrue("side A", card.matchesQuery("fingerhut"))
        assertTrue("side B", card.matchesQuery("THIMBLE"))
        assertTrue("the hint", card.matchesQuery("sewing"))
        assertTrue("words from both sides, any order", card.matchesQuery("thimble der"))
        assertTrue("a blank search finds all", card.matchesQuery(" "))
        assertTrue("umlauts as typed without them", Card(2, a = "die Füße").matchesQuery("fuesse"))
        assertFalse(card.matchesQuery("needle"))
        assertFalse("a file's name is not its text", Card(3, mediaA = "hand.wav", b = "die Hand").matchesQuery("wav"))
    }

    @Test
    fun favoritesAndRecentlyPlayed() {
        val never = quiz("never")
        val hearted = quiz("hearted").copy(favorite = true)
        val older = quiz("older").copy(lastPlayed = 1_000)
        val newer = quiz("newer").copy(lastPlayed = 2_000, favorite = true)
        val all = listOf(never, hearted, older, newer)
        assertEquals(listOf(hearted, newer), all.filter { it.passes(Filter.Favorites) })
        assertEquals(listOf(older, newer), all.filter { it.passes(Filter.Recent) })
        assertEquals("the last played first", listOf(newer, older), inListOrder(listOf(older, newer), setOf(Filter.Recent)))
        assertEquals("by name otherwise", listOf(older, newer), inListOrder(listOf(older, newer), setOf(Filter.Favorites)))
    }

    @Test
    fun heartedGroupsAreListedAmongTheFavorites() {
        val quizzes = listOf(
            quiz("one", "GA", "GA 147").copy(lastPlayed = 1_000),
            quiz("two", "GA", "GA 147"),
            quiz("three", "GA", "GA 013"),
            quiz("four", "German", "History").copy(favorite = true),
        )
        val hearts = setOf(listOf("GA", "GA 147"), listOf("GA", "GA 013"), listOf("GA"), listOf("German", "Core"))
        fun names(path: List<String>, query: String, vararg filters: Filter) =
            favoriteFolders(quizzes, hearts, path, NameSearch(query), filters.toSet()).map { it.name }

        val all = favoriteFolders(quizzes, hearts, emptyList(), NameSearch(""), setOf(Filter.Favorites))
        assertEquals("by name, but not one with nothing in it", listOf("GA", "GA 013", "GA 147"), all.map { it.name })
        assertEquals("all it holds, hearted or not", listOf(3, 1, 2), all.map { it.items.size })
        assertEquals(listOf(2, 0, 0), all.map { it.groups })
        assertEquals("inside the open group only", listOf("GA 013", "GA 147"), names(listOf("GA"), "", Filter.Favorites))
        assertEquals("by name or the groups around it", listOf("GA 147"), names(emptyList(), "147 ga", Filter.Favorites))
        assertEquals("the filters add up", listOf("GA", "GA 147"), names(emptyList(), "", Filter.Favorites, Filter.Recent))
        assertEquals(emptyList<String>(), names(emptyList(), "", Filter.Favorites, Filter.Pictures))
        assertEquals("with the Favorites filter only", emptyList<String>(), names(emptyList(), "ga", Filter.Recent))
    }

    @Test
    fun aGroupThatIsGoneLosesItsHeart() {
        val hearts = setOf(listOf("GA"), listOf("GA", "GA 147"))
        val quizzes = listOf(quiz("one", "GA", "GA 147"), quiz("three", "GA", "GA 013"))
        assertEquals(hearts, existingFavorites(quizzes, hearts))
        assertEquals(setOf(listOf("GA")), existingFavorites(quizzes.drop(1), hearts))
        assertEquals(emptySet<List<String>>(), existingFavorites(emptyList(), hearts))
    }

    @Test
    fun filtersLookAtTheCards() {
        val text = quiz("text").addCard("a", "b")
        val picture = quiz("picture").addCard("", "b", mediaA = "a.webp")
        val sound = quiz("sound").addCard("a", "b", soundB = "b.mp3")
        assertEquals(listOf(false, true, false), listOf(text, picture, sound).map { it.passes(Filter.Pictures) })
        assertEquals(listOf(false, false, true), listOf(text, picture, sound).map { it.passes(Filter.Sounds) })

        assertTrue("new cards are due", text.passes(Filter.Due))
        assertFalse(text.passes(Filter.Started))
        val card = text.cards.single()
        val picked = text.replaceCard(card.copy(statsPickAToB = card.statsPickAToB.answeredFirstTry()))
        assertTrue("answered in any mode", picked.passes(Filter.Started))
        assertTrue("still due in the mode it is set to", picked.passes(Filter.Due))
        assertFalse(picked.copy(settings = QuizSettings(mode = QuizMode.Pick)).passes(Filter.Due))
    }

    @Test
    fun filtersLookAtTheCatalog() {
        val entry = SampleEntry("Core pictures", "Core pictures.zip", "v2", 5, pictures = 5)
        val added = Quiz("q", "Core pictures", source = "Core pictures.zip", sourceVersion = "v2")
        val old = added.copy(sourceVersion = "v1")
        assertTrue(entry.passes(Filter.Pictures, null))
        assertFalse(entry.passes(Filter.Sounds, null))
        assertEquals(listOf(true, false, false), listOf(null, added, old).map { entry.passes(Filter.NotAdded, it) })
        assertEquals(listOf(false, false, true), listOf(null, added, old).map { entry.passes(Filter.Update, it) })
    }

    @Test
    fun theCatalogCarriesTheGroup() {
        val catalog = buildCatalog(mapOf("Core words.qzx" to "a\nb\n".toByteArray()), emptySet())
        assertEquals(listOf("German", "Core"), parseCatalog(catalog.toJson()).files.single().path)
        // A catalog from before there were groups, and one that puts a file elsewhere.
        val file = catalog.files.single()
        assertEquals(listOf("German", "Core"), file.copy(group = null).path)
        assertEquals(listOf("Other"), file.copy(group = listOf("Other")).path)
    }
}
