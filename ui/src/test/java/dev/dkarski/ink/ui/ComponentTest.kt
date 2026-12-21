package dev.dkarski.ink.ui

import android.os.Looper
import android.view.View
import androidx.activity.ComponentActivity
import androidx.compose.foundation.layout.Column
import androidx.compose.runtime.mutableStateOf
import androidx.compose.ui.platform.ComposeView
import androidx.compose.ui.platform.ViewRootForTest
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.SemanticsActions
import androidx.compose.ui.semantics.SemanticsProperties
import androidx.compose.ui.semantics.getOrNull
import com.mudita.mmd.ThemeMMD
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.Robolectric
import org.robolectric.RobolectricTestRunner
import org.robolectric.Shadows.shadowOf
import org.robolectric.annotation.Config

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [31], qualifiers = "mdpi")
class ComponentTest {
    @Test fun buttonKeepsSizeAndExposesOnlyAvailableActions() {
        val controller = Robolectric.buildActivity(ComponentActivity::class.java).setup()
        try {
            val view = ComposeView(controller.get())
            controller.get().setContentView(view)
            val enabled = mutableStateOf(true)
            var clicks = 0
            view.setContent {
                ThemeMMD {
                    Column {
                        AppButton("Save", { clicks++ }, enabled = enabled.value)
                        DottedDivider()
                    }
                }
            }
            for (active in listOf(true, false, true)) {
                enabled.value = active
                shadowOf(Looper.getMainLooper()).idle()
                view.measure(View.MeasureSpec.makeMeasureSpec(240, View.MeasureSpec.EXACTLY),
                    View.MeasureSpec.makeMeasureSpec(100, View.MeasureSpec.AT_MOST))
                view.layout(0, 0, view.measuredWidth, view.measuredHeight)
                assertEquals(49, view.height)
                val root = view.getChildAt(0) as ViewRootForTest
                val button = root.semanticsOwner.rootSemanticsNode.children.single()
                assertEquals(240, button.size.width)
                assertEquals(48, button.size.height)
                val config = button.config
                assertEquals(Role.Button, config[SemanticsProperties.Role])
                assertEquals(!active, SemanticsProperties.Disabled in config)
                val action = config.getOrNull(SemanticsActions.OnClick)
                if (active) {
                    assertEquals("Save", config[SemanticsProperties.Text].single().text)
                    assertTrue(action?.action?.invoke() == true)
                } else {
                    assertEquals(listOf("Save"), config[SemanticsProperties.ContentDescription])
                    assertNull(action)
                }
            }
            assertEquals(2, clicks)
        } finally {
            controller.pause().stop().destroy()
        }
    }
}
