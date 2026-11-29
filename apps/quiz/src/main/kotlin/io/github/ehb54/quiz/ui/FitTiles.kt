package io.github.ehb54.quiz.ui

import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.text.TextMeasurer
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.rememberTextMeasurer
import androidx.compose.ui.unit.Constraints
import androidx.compose.ui.unit.Density
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.TextUnit
import androidx.compose.ui.unit.dp
import kotlin.math.ceil

/** Between a tile's edge (a Match tile or a Pick choice) and what it shows. */
internal val TILE_PADDING = 8.dp

/** What a picture or a sound keeps of its tile's height above a hint. */
private val MEDIA_ABOVE_HINT = 40.dp

/** What a tile shows as text: its side's, unless that is a picture or a sound ([media]), and under it the hint peeked at. */
internal data class TileWords(val text: String, val media: Boolean = false, val hint: String = "")

/** How tiles show their text whole: at what size, and how tall each row of them has to be for it (if a tile is not that tall anyway). */
internal class TileFit(val style: TextStyle, val hintStyle: TextStyle, val heights: List<Dp>)

/**
 * Fits the text of [rows] of tiles, [width] wide, so that none of it is cut
 * off. Long text wraps and its row grows past [minHeight], as long as the rows
 * and the [spacing] between them fit in [room] together, or every row keeps
 * [minHeight]. Otherwise the text shrinks, at one size for all the tiles, as
 * far as [smallest]; what is still too long then makes its row as tall as it
 * takes, and the screen scrolls. Text also shrinks rather than break a word
 * that is wider than its tile. Hints count in the heights but not in the size,
 * so that peeking at one leaves the text as it is.
 */
@Composable
internal fun fitTiles(
    rows: List<List<TileWords>>,
    width: Dp,
    minHeight: Dp,
    spacing: Dp,
    room: Dp,
    style: TextStyle,
    smallest: TextUnit,
): TileFit {
    val measurer = rememberTextMeasurer(cacheSize = 0)
    val density = LocalDensity.current
    val hintStyle = MaterialTheme.typography.labelLarge
    return remember(rows, width, minHeight, spacing, room, style, smallest, measurer, density, hintStyle) {
        // A pixel less than the tile has: the two columns may differ by one.
        val inside = with(density) { (width - TILE_PADDING * 2).toPx().toInt() - 1 }.coerceAtLeast(1)
        val sizes = TileMeasurer(measurer, density, inside)
        val most = maxOf(room, total(rows.map { minHeight }, spacing))
        val scale = generateSequence(style.fontSize.value) { it - 1 }
            .takeWhile { it >= smallest.value }
            .map { it / style.fontSize.value }
            .toList()
            .let { scales ->
                scales.firstOrNull { scale ->
                    val scaled = style.scaled(scale)
                    val heights = rows.map { row -> sizes.height(row.map { it.copy(hint = "") }, scaled, hintStyle) }
                    total(heights.map { maxOf(minHeight, it) }, spacing) <= most && rows.flatten().none { sizes.breaksWord(it, scaled) }
                } ?: scales.last()
            }
        val fitted = style.scaled(scale)
        val fittedHint = hintStyle.scaled(scale)
        TileFit(fitted, fittedHint, rows.map { sizes.height(it, fitted, fittedHint) })
    }
}

private fun total(heights: List<Dp>, spacing: Dp): Dp =
    heights.fold(0.dp) { sum, height -> sum + height } + spacing * (heights.size - 1).coerceAtLeast(0)

private fun TextStyle.scaled(scale: Float) = copy(fontSize = fontSize * scale, lineHeight = lineHeight * scale)

private class TileMeasurer(private val measurer: TextMeasurer, private val density: Density, private val width: Int) {
    private fun layout(text: String, style: TextStyle) =
        measurer.measure(text, style, constraints = Constraints(maxWidth = width))

    private fun height(text: String, style: TextStyle): Dp =
        if (text.isBlank()) 0.dp else ceil(layout(text, style).size.height / density.density).dp

    /** The height a tile needs, padding and all; the extra dp makes up for rounding to pixels. */
    private fun height(words: TileWords, style: TextStyle, hintStyle: TextStyle): Dp {
        val hint = height(words.hint, hintStyle)
        val above = when {
            !words.media -> height(words.text, style)
            hint > 0.dp -> MEDIA_ABOVE_HINT
            else -> 0.dp
        }
        return TILE_PADDING * 2 + above + hint + 1.dp
    }

    /** The height a row needs: its tallest tile's. */
    fun height(row: List<TileWords>, style: TextStyle, hintStyle: TextStyle): Dp =
        row.maxOfOrNull { height(it, style, hintStyle) } ?: 0.dp

    fun breaksWord(words: TileWords, style: TextStyle): Boolean =
        !words.media && words.text.isNotBlank() && layout(words.text, style).multiParagraph.minIntrinsicWidth > width
}
