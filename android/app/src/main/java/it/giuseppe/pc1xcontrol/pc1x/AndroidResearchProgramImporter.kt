package it.giuseppe.pc1xcontrol.pc1x

import android.content.ContentResolver
import android.net.Uri
import java.io.IOException

/** SAF adapter; caller runs on an I/O dispatcher. No write or persisted permission. */
object AndroidResearchProgramImporter {
    fun read(resolver: ContentResolver, uri: Uri): ResearchProgramImport.Result = try {
        if (uri.scheme != ContentResolver.SCHEME_CONTENT) {
            ResearchProgramImport.Result.Error("Only files selected through the document picker are supported.")
        } else {
            resolver.openInputStream(uri)?.use(ResearchProgramImport::read)
                ?: ResearchProgramImport.Result.Error("The selected file could not be opened.")
        }
    } catch (_: IOException) {
        ResearchProgramImport.Result.Error("The selected file could not be read.")
    } catch (_: SecurityException) {
        ResearchProgramImport.Result.Error("Read access to the selected file was denied.")
    }
}
