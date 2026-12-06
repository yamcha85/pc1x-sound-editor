package it.giuseppe.pc1xcontrol.ui

import android.content.ContentResolver
import android.net.Uri
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import it.giuseppe.pc1xcontrol.pc1x.AndroidSoundInspectionImporter
import it.giuseppe.pc1xcontrol.pc1x.SoundInspectionState
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

/** The valid selection stays in memory across navigation and configuration changes. */
internal class SoundInspectionViewModel : ViewModel() {
    var state by mutableStateOf(SoundInspectionState())
        private set
    var loading by mutableStateOf(false)
        private set

    fun select(resolver: ContentResolver, uri: Uri?) {
        if (uri == null || loading) return
        loading = true
        viewModelScope.launch {
            try {
                val selection = withContext(Dispatchers.IO) { AndroidSoundInspectionImporter.read(resolver, uri) }
                state = state.afterSelection(selection)
            } finally {
                loading = false
            }
        }
    }
}
