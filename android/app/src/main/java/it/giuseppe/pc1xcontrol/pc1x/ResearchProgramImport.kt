package it.giuseppe.pc1xcontrol.pc1x

import java.io.ByteArrayOutputStream
import java.io.IOException
import java.io.InputStream

/** Offline import: only the observed frame form is accepted; source bytes are not retained. */
object ResearchProgramImport {
    const val MAX_BYTES = 1500
    sealed interface Result {
        data class Success(val program: ResearchProgramCodec.Decoded) : Result
        data class Error(val message: String) : Result
    }

    fun parse(bytes: ByteArray): Result {
        if (bytes.size > MAX_BYTES) return Result.Error("File exceeds the 1500-byte research limit.")
        return try {
            Result.Success(ResearchProgramCodec.frame(bytes))
        } catch (_: IllegalArgumentException) {
            Result.Error("Unsupported or invalid Program frame. Check the file, checksum and format.")
        }
    }

    fun read(stream: InputStream): Result {
        return try {
        val out = ByteArrayOutputStream()
        val buffer = ByteArray(256)
        while (true) {
            val count = stream.read(buffer, 0, minOf(buffer.size, MAX_BYTES + 1 - out.size()))
            if (count == -1) break
            if (count == 0) {
                val single = stream.read()
                if (single == -1) break
                out.write(single)
            } else out.write(buffer, 0, count)
            if (out.size() > MAX_BYTES) return Result.Error("File exceeds the 1500-byte research limit.")
        }
        parse(out.toByteArray())
        } catch (_: IOException) {
            Result.Error("The selected file could not be read.")
        } catch (_: SecurityException) {
            Result.Error("Read access to the selected file was denied.")
        }
    }
}
