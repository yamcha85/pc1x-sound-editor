package it.giuseppe.pc1xcontrol.pc1x

import android.content.ContentResolver
import android.net.Uri
import java.io.IOException
import java.nio.charset.CharacterCodingException
import org.json.JSONException

/** Reads an ephemeral, local SAF selection on the I/O dispatcher. */
internal object AndroidSoundInspectionImporter {
    fun read(resolver: ContentResolver, uri: Uri): SoundInspectionSelection = try {
        if (uri.scheme != ContentResolver.SCHEME_CONTENT) {
            SoundInspectionSelection.Failed("Seleziona un documento tramite il selettore file.")
        } else {
            resolver.openInputStream(uri)?.use { stream ->
                val report = SoundInspectionDecoder.decode(SoundInspectionDecoder.readBounded(stream))
                SoundInspectionSelection.Accepted(report)
            } ?: SoundInspectionSelection.Failed("Impossibile aprire il rapporto.")
        }
    } catch (error: SoundInspectionTooLarge) {
        SoundInspectionSelection.Failed("Il rapporto supera il limite di ${error.limitBytes / 1024} KiB.")
    } catch (_: CharacterCodingException) {
        SoundInspectionSelection.Failed("Il rapporto deve essere un documento UTF-8.")
    } catch (_: IllegalArgumentException) {
        invalid()
    } catch (_: JSONException) {
        invalid()
    } catch (_: SecurityException) {
        SoundInspectionSelection.Failed("Accesso al rapporto negato.")
    } catch (_: IOException) {
        SoundInspectionSelection.Failed("Impossibile leggere il rapporto.")
    }

    private fun invalid() = SoundInspectionSelection.Failed("Rapporto non valido o versione non supportata.")
}
