package com.fairfit.fft

import android.Manifest
import android.os.Build
import android.os.Bundle
import android.view.WindowManager
import androidx.activity.ComponentActivity
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.runtime.*
import com.fairfit.fft.ui.*
import com.fairfit.fft.ui.theme.FftTheme

class MainActivity : ComponentActivity() {
    private var fftController: FftController? = null

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        setContent {
            val store = remember { ProfileStore(this) }
            var profile by remember { mutableStateOf(store.loadProfile()) }
            var mode by remember { mutableStateOf("participant") }
            FftTheme {
                when (mode) {
                    "participant" -> ParticipantScreen(profile) {
                        store.saveProfile(it)
                        profile = it
                        mode = "choose"
                    }
                    "choose" -> ModeChooser(profile) { mode = it }
                    "demo" -> DemoScreen { mode = "choose" }
                    "bcc" -> BccScreen { mode = "choose" }
                    "live" -> LiveApp {
                        profile = store.loadProfile()
                        mode = "choose"
                    }
                    else -> MarchScreen(mode.startsWith("Seated"), mode.endsWith("Demo"), profile) { mode = "choose" }
                }
            }
        }
    }

    @Composable
    private fun LiveApp(exit: () -> Unit) {
            val controller = remember { FftController(this) }
            DisposableEffect(controller) {
                fftController = controller
                onDispose {
                    fftController = null
                    controller.release()
                }
            }
            val permissionLauncher = rememberLauncherForActivityResult(
                ActivityResultContracts.RequestMultiplePermissions()
            ) { controller.refreshPermissions() }

                FftApp(
                    changeMode = { if (controller.uiState.testStatus != TestStatus.RUNNING) exit() },
                    controller = controller,
                    requestPermissions = {
                        val permissions = buildList {
                            if (Build.VERSION.SDK_INT >= 31) {
                                add(Manifest.permission.BLUETOOTH_SCAN)
                                add(Manifest.permission.BLUETOOTH_CONNECT)
                            } else {
                                add(Manifest.permission.ACCESS_FINE_LOCATION)
                            }
                            if (Build.VERSION.SDK_INT >= 29) add(Manifest.permission.ACTIVITY_RECOGNITION)
                        }
                        permissionLauncher.launch(permissions.toTypedArray())
                    }
                )
    }

    override fun onStop() {
        super.onStop()
        fftController?.let { if (it.uiState.testStatus == TestStatus.RUNNING) it.stopTest("Safety stop: FFT left the foreground") }
    }

}
