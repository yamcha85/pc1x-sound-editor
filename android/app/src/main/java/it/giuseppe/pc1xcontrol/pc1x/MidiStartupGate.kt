package it.giuseppe.pc1xcontrol.pc1x

import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow

/**
 * Cold-start is always offline. No transport call occurs until a foreground user
 * explicitly requests receive-only access. Opt-in is never persisted across stops.
 *
 * This is a connection gate, NOT a grant to transmit MIDI/Program/SysEx.
 */
class MidiStartupGate(private val transport: Transport) {
    interface Transport {
        fun connectReceiveOnly()
        fun disconnect()
    }

    data class State(
        val foreground: Boolean = false,
        val receiveOnlyRequested: Boolean = false,
        val error: String? = null,
    )

    private val mutableState = MutableStateFlow(State())
    val state: StateFlow<State> = mutableState.asStateFlow()

    fun onForeground() {
        // IMPORTANT: this does not enumerate, request USB permission or open MIDI.
        mutableState.value = mutableState.value.copy(foreground = true, error = null)
    }

    fun requestReceiveOnly(): Boolean {
        val before = mutableState.value
        if (!before.foreground) {
            mutableState.value = before.copy(error = "Open the app before enabling MIDI reception.")
            return false
        }
        if (before.receiveOnlyRequested) return true
        return try {
            transport.connectReceiveOnly()
            mutableState.value = State(foreground = true, receiveOnlyRequested = true)
            true
        } catch (_: SecurityException) {
            runCatching { transport.disconnect() }
            mutableState.value = State(foreground = true,
                error = "MIDI connection denied by Android. No port remains enabled.")
            false
        } catch (_: RuntimeException) {
            runCatching { transport.disconnect() }
            mutableState.value = State(foreground = true,
                error = "MIDI connection unavailable. Inspect the passive device list.")
            false
        }
    }

    fun disconnect() {
        val before = mutableState.value
        if (before.receiveOnlyRequested) transport.disconnect()
        mutableState.value = State(foreground = before.foreground)
    }

    fun onBackground() {
        // No saved opt-in across foreground sessions; cold resume is offline again.
        if (mutableState.value.receiveOnlyRequested) transport.disconnect()
        mutableState.value = State()
    }
}
