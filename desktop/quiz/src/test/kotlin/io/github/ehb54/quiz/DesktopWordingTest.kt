package io.github.ehb54.quiz

import org.junit.Assert.assertTrue
import org.junit.Test
import org.w3c.dom.Element
import java.io.File
import javax.xml.parsers.DocumentBuilderFactory

/**
 * The desktop's own wording (src/main/res: "Click" where the phone says "Tap")
 * must be in every language the Android app has, or the translation of the
 * phone's wording would show through on the desktop.
 */
class DesktopWordingTest {
    private val root = File(System.getProperty("quiz.root"))

    private fun names(file: File): Set<String> {
        if (!file.isFile) return emptySet()
        val nodes = DocumentBuilderFactory.newInstance().newDocumentBuilder().parse(file).documentElement.childNodes
        return (0 until nodes.length).mapNotNull { (nodes.item(it) as? Element)?.getAttribute("name") }.toSet()
    }

    @Test
    fun everyLanguageHasTheDesktopWording() {
        val android = File(root, "apps/quiz/src/main/res")
        val desktop = File(root, "desktop/quiz/src/main/res")
        val own = names(File(desktop, "values/strings.xml"))
        val languages = android.listFiles { file -> file.name.startsWith("values-") }.orEmpty()
        assertTrue("no translations in $android", languages.isNotEmpty())
        for (language in languages) {
            // Only what that folder translates: values-b+de+formal leaves the rest to values-de.
            val translated = names(File(language, "strings.xml")) intersect own
            val missing = translated - names(File(desktop, "${language.name}/strings.xml"))
            assertTrue("desktop/quiz/src/main/res/${language.name} lacks $missing", missing.isEmpty())
        }
    }
}
