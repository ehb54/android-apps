package io.github.ehb54.quiz

import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.test.core.app.ActivityScenario
import com.sun.net.httpserver.HttpServer
import io.github.ehb54.quiz.data.SampleLibrary
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Test
import java.io.File
import java.net.InetSocketAddress
import java.util.concurrent.atomic.AtomicInteger

/**
 * When a sample file can't be downloaded, Add all tries it once, not once for
 * each of its quizzes, says once how many were not added, and stays there to
 * try again.
 */
class SampleFileOfflineUiTest : QuizUiTest() {
    /** The site serves the sample files; otherwise only the catalog. */
    @Volatile
    private var up = false

    /** How often the site was asked for a sample file. */
    private val asked = AtomicInteger()

    private val site = HttpServer.create(InetSocketAddress("127.0.0.1", 0), 0).apply {
        createContext("/") { exchange ->
            val file = File("samples", exchange.requestURI.path.removePrefix("/"))
            if (file.name != "catalog.json") asked.incrementAndGet()
            if (file.name == "catalog.json" || up) {
                val bytes = file.readBytes()
                exchange.sendResponseHeaders(200, bytes.size.toLong())
                exchange.responseBody.use { it.write(bytes) }
            } else {
                exchange.sendResponseHeaders(503, -1)
            }
            exchange.close()
        }
        start()
    }

    @After
    fun stopSite() = site.stop(0)

    @Test
    fun aFileThatCannotBeDownloadedIsTriedOnce() {
        SampleLibrary.baseUrl = "http://127.0.0.1:${site.address.port}/"
        ActivityScenario.launch(MainActivity::class.java).use {
            compose.waitForText("No quizzes yet", substring = true)
            openSamples()
            openGroup("German")
            openGroup("History")
            pressInList("Add all of History nouns")
            waitForMessage("3 sample quizzes could not be added. Check the connection and try again.")
            assertEquals(1, asked.get())

            up = true
            pressInList("Add all of History nouns")
            waitForMessage("Added 3 sample quizzes.")
            compose.onNodeWithContentDescription("Add all of History nouns").assertDoesNotExist()
            assertEquals("downloaded once for all three", 2, asked.get())
        }
    }
}
