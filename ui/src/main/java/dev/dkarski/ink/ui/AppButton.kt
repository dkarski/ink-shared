package dev.dkarski.ink.ui

import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.defaultMinSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.drawWithCache
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.PathEffect
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.disabled
import androidx.compose.ui.semantics.role
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import com.mudita.mmd.components.buttons.ButtonDefaultsMMD
import com.mudita.mmd.components.buttons.ButtonMMD
import com.mudita.mmd.components.text.TextMMD

/** A 48 dp MMD action. Supply a layout modifier to replace the default full width. */
@Composable
fun AppButton(
    text: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier.fillMaxWidth(),
    enabled: Boolean = true,
) {
    val sized = modifier.height(48.dp)
    if (enabled) {
        ButtonMMD(onClick, sized) { ButtonLabel(text) }
        return
    }

    // Match MMD's label and padding while replacing its grey fill with a dotted outline.
    val ink = MaterialTheme.colorScheme.onBackground
    Box(
        sized.defaultMinSize(ButtonDefaultsMMD.minWidth, ButtonDefaultsMMD.minHeight)
            .drawWithCache {
                // Pixel units match the original E Ink stroke at all densities.
                val stroke = Stroke(
                    width = 2f, cap = StrokeCap.Round,
                    pathEffect = PathEffect.dashPathEffect(floatArrayOf(0.1f, 5f)),
                )
                val radius = CornerRadius(ButtonDefaultsMMD.buttonCornerRadius.toPx())
                onDrawBehind {
                    drawRoundRect(
                        ink, Offset(1f, 1f), Size(size.width - 2f, size.height - 2f),
                        radius, style = stroke,
                    )
                }
            }
            .clearAndSetSemantics {
                contentDescription = text
                role = Role.Button
                disabled()
            },
        contentAlignment = Alignment.Center,
    ) {
        Box(Modifier.padding(horizontal = 16.dp)) { ButtonLabel(text) }
    }
}

@Composable
private fun ButtonLabel(text: String) {
    TextMMD(
        text, style = MaterialTheme.typography.labelLarge, fontWeight = FontWeight.Black,
        maxLines = 1, overflow = TextOverflow.Ellipsis,
    )
}
