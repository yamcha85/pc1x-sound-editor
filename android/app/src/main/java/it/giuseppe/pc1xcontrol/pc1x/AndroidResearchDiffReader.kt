package it.giuseppe.pc1xcontrol.pc1x

import android.content.ContentResolver
import android.net.Uri
import java.io.IOException

/** I/O adapter for an ephemeral SAF selection; call off the UI thread. */
internal object AndroidResearchDiffReader {
    sealed interface Result {
        data class Success(val bytes: ByteArray) : Result
        data class Error(val message: String) : Result
    }
    fun read(resolver: ContentResolver, uri: Uri): Result = try {
        if (uri.scheme != ContentResolver.SCHEME_CONTENT) Result.Error("Select a document using the file picker.")
        else resolver.openInputStream(uri)?.use { Result.Success(ResearchDiffModel.readBounded(it)) }
            ?: Result.Error("Unable to open the selected file.")
    } catch (_: SecurityException) {
        Result.Error("Read access to the selected file was denied.")
    } catch (e: IllegalArgumentException) {
        Result.Error(if (e.message == "oversize") "File exceeds the 1500-byte limit." else "Unable to open the selected file.")
    } catch (_: IOException) {
        Result.Error("Unable to read the selected file.")
    }
}
