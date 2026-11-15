package it.giuseppe.pc1xcontrol.pc1x

import android.content.Context
import android.util.AtomicFile
import java.io.ByteArrayOutputStream
import java.io.File
import java.io.FileNotFoundException
import java.io.IOException

/** noBackupFilesDir is app-private and excluded from Android cloud backup. */
internal class AndroidSyntheticArchiveStore(context: Context) : SyntheticArchiveStore {
    private val file = AtomicFile(File(context.noBackupFilesDir, "synthetic_history_v1.bin"))
    override fun read(): ByteArray? {
        val stream = try { file.openRead() } catch (_: FileNotFoundException) { return null }
        return stream.use { input ->
            val out = ByteArrayOutputStream(); val buffer = ByteArray(256)
            while (true) {
                val n = input.read(buffer)
                if (n < 0) break
                if (n == 0) continue
                if (out.size() + n > SyntheticArchiveCodec.MAX_BYTES) throw IllegalArgumentException("Archive too large")
                out.write(buffer, 0, n)
            }
            out.toByteArray()
        }
    }
    override fun write(bytes: ByteArray) {
        require(bytes.size <= SyntheticArchiveCodec.MAX_BYTES)
        val output = file.startWrite()
        try { output.write(bytes); file.finishWrite(output) }
        catch (e: Exception) { file.failWrite(output); throw e }
    }
    override fun delete() {
        file.delete()
        if (file.baseFile.exists() || File(file.baseFile.path + ".bak").exists()) throw IOException("Delete failed")
    }
}
