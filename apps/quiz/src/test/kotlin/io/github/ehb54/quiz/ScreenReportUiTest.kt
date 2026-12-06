package io.github.ehb54.quiz

import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.test.core.app.ActivityScenario
import com.sun.net.httpserver.HttpServer
import io.github.ehb54.quiz.data.REPORT_FIELDS
import io.github.ehb54.quiz.data.ReportForm
import io.github.ehb54.quiz.model.QuizSettings
import org.junit.Assert.assertEquals
import org.junit.Test
import java.net.InetSocketAddress
import java.net.URLDecoder
import java.util.concurrent.LinkedBlockingQueue

/**
 * The flag on a screen with no cards on it: the report says which screen it is,
 * and the quiz if one is open, with "(none)" for what it has no answer to.
 */
class ScreenReportUiTest : QuizUiTest() {
    init {
        // A text field in a dialog keeps Robolectric's Compose from going idle; ReportsTest covers notes.
        ReportForm.notes = false
    }

    /** What the form got, report by report, by question. */
    private val received = LinkedBlockingQueue<Map<String, String>>()

    @Test
    fun aScreenReportNamesTheScreenAndItsQuiz() {
        val server = HttpServer.create(InetSocketAddress("127.0.0.1", 0), 0)
        server.createContext("/forms/d/e/test/formResponse") { exchange ->
            val body = exchange.requestBody.readBytes().toString(Charsets.UTF_8)
            received.add(
                body.split('&').associate {
                    URLDecoder.decode(it.substringBefore('='), "UTF-8").removePrefix("entry.") to
                        URLDecoder.decode(it.substringAfter('='), "UTF-8")
                },
            )
            exchange.sendResponseHeaders(200, -1)
            exchange.close()
        }
        server.start()
        val questions = REPORT_FIELDS.joinToString("&") { "entry.$it=$it" }
        ReportForm.link = "http://127.0.0.1:${server.address.port}/forms/d/e/test/viewform?usp=pp_url&$questions"
        saveListeningQuiz(QuizSettings())
        try {
            ActivityScenario.launch(MainActivity::class.java).use {
                // The quiz list: no quiz, no cards.
                compose.waitForText("Listening")
                reportIssue("Something else")
                waitForMessage("Report sent. Thank you.")
                val fromList = compose.nextReport(received, "the quiz list's report")
                assertEquals("Something else", fromList["Problem"])
                assertEquals("(none)", fromList["Quiz"])
                assertEquals("Quiz list", fromList["Mode"])
                assertEquals("(none)", fromList["Cards"])

                // A quiz's page: that quiz.
                compose.onNodeWithText("Listening").performClick()
                compose.waitForText("Start (3 cards due)")
                reportIssue("Something else")
                waitForMessage("Report sent. Thank you.")
                val fromQuiz = compose.nextReport(received, "the quiz page's report")
                assertEquals("Listening", fromQuiz["Quiz"])
                assertEquals("Quiz page", fromQuiz["Mode"])
                assertEquals("(none)", fromQuiz["Cards"])
            }
        } finally {
            server.stop(0)
        }
    }
}
