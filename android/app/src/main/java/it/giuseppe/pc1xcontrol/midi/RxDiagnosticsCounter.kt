package it.giuseppe.pc1xcontrol.midi

import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow

/** Counts complete parser messages only; retains no bytes, names or logs. */
internal class RxDiagnosticsCounter(private val limit: Int = 1_000_000) {
    init { require(limit > 0) }
    data class Counts(val total: Int = 0, val notes: Int = 0, val controls: Int = 0, val sysex: Int = 0, val other: Int = 0)
    private val mutable = MutableStateFlow(Counts())
    val state: StateFlow<Counts> = mutable.asStateFlow()
    private var generation: Long? = null
    private var latest = Long.MIN_VALUE
    @Synchronized fun begin(token: Long) { if (token > latest) { latest = token; generation = token } }
    @Synchronized fun end(token: Long) { if (token >= latest) { latest = token; generation = null } }
    @Synchronized fun reset() { mutable.value = Counts() }
    @Synchronized fun accept(token: Long, firstByte: Int) {
        if (generation != token) return
        val c = mutable.value
        fun inc(n: Int) = if (n < limit) n + 1 else limit
        val kind = firstByte and 255
        mutable.value = when {
            kind in 0x80..0x9f -> c.copy(total = inc(c.total), notes = inc(c.notes))
            kind in 0xb0..0xbf -> c.copy(total = inc(c.total), controls = inc(c.controls))
            kind == 0xf0 -> c.copy(total = inc(c.total), sysex = inc(c.sysex))
            else -> c.copy(total = inc(c.total), other = inc(c.other))
        }
    }
}
