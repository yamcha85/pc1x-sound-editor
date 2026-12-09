package it.giuseppe.pc1xcontrol

import android.os.Bundle
import android.view.View
import android.view.WindowInsets
import android.view.WindowManager
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.lifecycle.ViewModelProvider
import it.giuseppe.pc1xcontrol.midi.AndroidMidiManager
import it.giuseppe.pc1xcontrol.pc1x.Pc1xController
import it.giuseppe.pc1xcontrol.ui.Pc1xApp
import it.giuseppe.pc1xcontrol.ui.SoundInspectionViewModel

class MainActivity : ComponentActivity() {
    private lateinit var controller: Pc1xController

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        controller = Pc1xController(AndroidMidiManager(applicationContext), applicationContext)
        val inspection = ViewModelProvider(this)[SoundInspectionViewModel::class.java]
        setContent { Pc1xApp(controller, inspection) }
        // The Compose content creates the decor view; apply immersive mode afterwards.
        window.decorView.post { enterTouchscreenMode() }
    }

    /** A stage-friendly tablet surface: no accidental status/navigation-bar taps while playing. */
    private fun enterTouchscreenMode() {
        if (android.os.Build.VERSION.SDK_INT >= android.os.Build.VERSION_CODES.R) {
            window.setDecorFitsSystemWindows(false)
            window.decorView.windowInsetsController?.let { controller ->
                controller.hide(WindowInsets.Type.systemBars())
                controller.systemBarsBehavior =
                    android.view.WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
            }
        } else {
            @Suppress("DEPRECATION")
            window.decorView.systemUiVisibility = (
                View.SYSTEM_UI_FLAG_FULLSCREEN or
                    View.SYSTEM_UI_FLAG_HIDE_NAVIGATION or
                    View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY or
                    View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN or
                    View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION or
                    View.SYSTEM_UI_FLAG_LAYOUT_STABLE
                )
        }
    }

    override fun onWindowFocusChanged(hasFocus: Boolean) {
        super.onWindowFocusChanged(hasFocus)
        if (hasFocus) enterTouchscreenMode()
    }

    override fun onStart() {
        super.onStart()
        controller.start()
    }

    override fun onStop() {
        controller.stop()
        super.onStop()
    }

    override fun onDestroy() {
        controller.close()
        super.onDestroy()
    }
}
