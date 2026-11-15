package it.giuseppe.pc1xcontrol.pc1x

import java.io.ByteArrayInputStream
import java.io.ByteArrayOutputStream
import java.io.DataInputStream
import java.io.DataOutputStream
import java.io.IOException
import java.security.MessageDigest

/** Version 1: magic/version, cursor, next ID, count, synthetic rows and SHA-256 trailer. */
internal object SyntheticArchiveCodec {
    private const val MAGIC = 0x53484431
    private const val VERSION = 1
    const val MAX_BYTES = 2048
    class UnsupportedVersion : IllegalArgumentException()
    private fun digest(bytes: ByteArray) = MessageDigest.getInstance("SHA-256").digest(bytes)
    fun encode(model: SyntheticDraftHistory): ByteArray {
        val a = model.archive()
        // Validate even internally constructed input before writing it.
        SyntheticDraftHistory.fromArchive(a)
        val output = ByteArrayOutputStream()
        DataOutputStream(output).use { out ->
            out.writeInt(MAGIC); out.writeInt(VERSION); out.writeInt(a.cursor); out.writeLong(a.nextId); out.writeInt(a.snapshots.size)
            a.snapshots.forEach { row ->
                val values = row.values.map(Int::toByte).toByteArray()
                out.writeLong(row.id); out.writeLong(row.timestampMs); out.write(values); out.write(digest(values))
            }
        }
        val body = output.toByteArray(); return body + digest(body)
    }
    fun decode(bytes: ByteArray): SyntheticDraftHistory {
        require(bytes.size in 108..MAX_BYTES) { "Invalid size" }
        val body = bytes.copyOfRange(0, bytes.size - 32)
        require(MessageDigest.isEqual(digest(body), bytes.copyOfRange(bytes.size - 32, bytes.size))) { "Invalid archive digest" }
        val input = DataInputStream(ByteArrayInputStream(body))
        try {
            require(input.readInt() == MAGIC) { "Invalid magic" }
            if (input.readInt() != VERSION) throw UnsupportedVersion()
            val cursor = input.readInt(); val nextId = input.readLong(); val count = input.readInt()
            require(count in 1..SyntheticDraftHistory.MAX_REVISIONS) { "Invalid revision count" }
            require(body.size == 24 + count * 52) { "Invalid archive length" }
            val rows = (0 until count).map {
                val id = input.readLong(); val timestamp = input.readLong()
                val values = ByteArray(4); input.readFully(values)
                val expected = ByteArray(32); input.readFully(expected)
                require(MessageDigest.isEqual(expected, digest(values))) { "Invalid snapshot digest" }
                SyntheticDraftHistory.Snapshot(id, timestamp, IntArray(4) { index -> values[index].toInt() and 255 })
            }
            require(input.available() == 0)
            return SyntheticDraftHistory.fromArchive(SyntheticDraftHistory.Archive(rows, cursor, nextId))
        } catch (e: IOException) { throw IllegalArgumentException("Truncated archive", e) }
    }
}

internal interface SyntheticArchiveStore {
    fun read(): ByteArray?
    /** Implementations must preserve the previous complete archive if writing fails. */
    fun write(bytes: ByteArray)
    fun delete()
}
internal class SyntheticArchiveRepository(private val store: SyntheticArchiveStore) {
    sealed interface Load {
        data object Missing : Load
        data object Corrupt : Load
        data object Unsupported : Load
        data object Unavailable : Load
        data class Found(val history: SyntheticDraftHistory) : Load
    }
    fun load(): Load = try {
        val data = store.read() ?: return Load.Missing
        Load.Found(SyntheticArchiveCodec.decode(data))
    } catch (_: SyntheticArchiveCodec.UnsupportedVersion) { Load.Unsupported }
      catch (_: IllegalArgumentException) { Load.Corrupt }
      catch (_: IOException) { Load.Unavailable }
      catch (_: SecurityException) { Load.Unavailable }
    fun save(history: SyntheticDraftHistory) { store.write(SyntheticArchiveCodec.encode(history)) }
    fun delete() = store.delete()
}
