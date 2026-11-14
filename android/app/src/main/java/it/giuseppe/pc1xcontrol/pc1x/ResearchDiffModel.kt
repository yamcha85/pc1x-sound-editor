package it.giuseppe.pc1xcontrol.pc1x

import java.io.ByteArrayOutputStream
import java.io.InputStream
import java.security.MessageDigest

/** In-memory comparison only. No file writes, export, MIDI or Program edits. */
internal class ResearchDiffModel {
    enum class Side { A, B }
    data class Selection(val name: String, val hash: String, val layers: Int)
    data class State(val a: Selection? = null, val b: Selection? = null, val report: ResearchProgramDiff.Report? = null, val error: String? = null)
    private var aBytes: ByteArray? = null
    private var bBytes: ByteArray? = null
    var state = State(); private set

    fun select(side: Side, input: ByteArray): State {
        if (side == Side.A) aBytes = null else bBytes = null
        state = if (side == Side.A) state.copy(a = null, report = null, error = null) else state.copy(b = null, report = null, error = null)
        return try {
            require(input.size <= ResearchProgramImport.MAX_BYTES) { "oversize" }
            val bytes = input.copyOf()
            val decoded = ResearchProgramCodec.frame(bytes)
            val hash = MessageDigest.getInstance("SHA-256").digest(bytes).take(6).joinToString("") { "%02x".format(it) }
            val selection = Selection(decoded.name.orEmpty(), hash, decoded.layers.size)
            if (side == Side.A) { aBytes = bytes; state = state.copy(a = selection) }
            else { bBytes = bytes; state = state.copy(b = selection) }
            state
        } catch (e: IllegalArgumentException) { fail(side, failureMessage(e)) }
    }

    fun fail(side: Side, message: String): State {
        if (side == Side.A) { aBytes = null; state = state.copy(a = null, report = null, error = message) }
        else { bBytes = null; state = state.copy(b = null, report = null, error = message) }
        return state
    }

    fun compare(): State {
        val a = aBytes; val b = bBytes
        if (a == null || b == null) { state = state.copy(report = null, error = "Select two valid Program files."); return state }
        state = try { state.copy(report = ResearchProgramDiff.compare(a, b), error = null) }
        catch (e: IllegalArgumentException) { state.copy(report = null, error = failureMessage(e)) }
        return state
    }

    fun clear(): State { aBytes = null; bBytes = null; state = State(); return state }

    companion object {
        fun failureMessage(error: IllegalArgumentException): String = when (error.message) {
            "checksum" -> "Invalid checksum: file cannot be compared."
            "Different body sizes" -> "Incompatible Program sizes."
            "Different Program headers or metadata" -> "Different Program headers or metadata."
            "oversize" -> "File exceeds the 1500-byte limit."
            else -> "Unsupported or invalid Program frame."
        }

        /** Reads at most MAX_BYTES+1, then rejects oversized data before parsing. */
        fun readBounded(stream: InputStream): ByteArray {
            val out = ByteArrayOutputStream(); val buffer = ByteArray(256)
            while (true) {
                val n = stream.read(buffer, 0, minOf(buffer.size, ResearchProgramImport.MAX_BYTES + 1 - out.size()))
                if (n < 0) break
                if (n == 0) { val byte = stream.read(); if (byte < 0) break; out.write(byte) }
                else out.write(buffer, 0, n)
                require(out.size() <= ResearchProgramImport.MAX_BYTES) { "oversize" }
            }
            return out.toByteArray()
        }
    }
}
