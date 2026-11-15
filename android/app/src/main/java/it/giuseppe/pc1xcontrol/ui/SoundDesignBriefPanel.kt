package it.giuseppe.pc1xcontrol.ui

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.platform.LocalSoftwareKeyboardController
import androidx.compose.ui.unit.dp
import it.giuseppe.pc1xcontrol.pc1x.SoundDesignBrief

/** In-memory notes only; no file access, audio analysis, or MIDI. */
@Composable
fun SoundDesignBriefPanel() {
    val focusManager = LocalFocusManager.current
    val keyboardController = LocalSoftwareKeyboardController.current
    var request by remember { mutableStateOf("") }
    var artist by remember { mutableStateOf("") }
    var track by remember { mutableStateOf("") }
    var segment by remember { mutableStateOf("") }
    var audio by remember { mutableStateOf("") }
    var character by remember { mutableStateOf("") }
    var attack by remember { mutableStateOf("") }
    var release by remember { mutableStateOf("") }
    var brightness by remember { mutableStateOf("") }
    var body by remember { mutableStateOf("") }
    var effects by remember { mutableStateOf("") }
    var aftertouch by remember { mutableStateOf("") }
    var controls by remember { mutableStateOf("") }
    var preview by remember { mutableStateOf<String?>(null) }
    var error by remember { mutableStateOf<String?>(null) }
    Column(Modifier.fillMaxWidth().padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text("SOUND DESIGN BRIEF", style = MaterialTheme.typography.titleLarge)
        Text("Describe any sound or musical reference. Local audio is descriptive only: nothing is uploaded or analyzed.")
        Text("Research only: PC1X deep controls are unverified. No Program is generated or sent.")
        @Composable fun Field(label: String, value: String, change: (String) -> Unit) {
            OutlinedTextField(value, { change(it); preview = null }, Modifier.fillMaxWidth(), label = { Text(label) })
        }
        Field("Desired sound (required)", request) { request = it }
        Field("Artist (optional)", artist) { artist = it }
        Field("Track (optional)", track) { track = it }
        Field("Time or passage (optional)", segment) { segment = it }
        Field("Local audio description (optional)", audio) { audio = it }
        Field("Character", character) { character = it }
        Field("Attack", attack) { attack = it }
        Field("Release", release) { release = it }
        Field("Brightness", brightness) { brightness = it }
        Field("Body / distortion", body) { body = it }
        Field("Effects", effects) { effects = it }
        Field("Aftertouch", aftertouch) { aftertouch = it }
        Field("Live controls", controls) { controls = it }
        Button(onClick = {
            keyboardController?.hide()
            focusManager.clearFocus()
            runCatching { SoundDesignBrief(request, artist, track, segment, audio, character, attack, release, brightness, body, effects, aftertouch, controls).toJson() }
                .onSuccess { preview = it; error = null }.onFailure { error = it.message; preview = null }
        }) { Text("CREATE BRIEF") }
        error?.let { Text(it, color = MaterialTheme.colorScheme.error) }
        preview?.let { Text("IN-MEMORY BRIEF · RESEARCH ONLY"); Text(it) }
    }
}
