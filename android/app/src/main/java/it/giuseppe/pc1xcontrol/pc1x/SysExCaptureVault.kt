package it.giuseppe.pc1xcontrol.pc1x

import android.content.Context
import android.net.Uri
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import java.io.File
import java.io.StringWriter
import java.security.MessageDigest
import java.util.Properties
import java.util.UUID
import java.util.concurrent.Executors

data class SysExCaptureRecord(
    val id: String,
    val capturedAtMillis: Long,
    val deviceName: String,
    val transport: String,
    val receivePort: Int?,
    val operationNote: String,
    val byteCount: Int,
    val sha256: String,
    val fileName: String,
)

data class SysExVaultState(
    val capturing: Boolean = false,
    val captureStartedAtMillis: Long? = null,
    val operationNote: String = "",
    val records: List<SysExCaptureRecord> = emptyList(),
    val error: String? = null,
)

/** App-private, append-only store for real SysEx captures and their provenance. */
class SysExCaptureVault(context: Context) : AutoCloseable {
    private val directory = File(context.applicationContext.filesDir, "sysex-vault").apply { mkdirs() }
    private val writer = Executors.newSingleThreadExecutor { runnable ->
        Thread(runnable, "PC1X-SysEx-Vault").apply { isDaemon = true }
    }
    /** Guarded by this instance monitor, as are lifecycle and capture entry points. */
    private var closed = false
    private val _state = MutableStateFlow(SysExVaultState(records = loadRecords()))
    val state: StateFlow<SysExVaultState> = _state.asStateFlow()

    @Synchronized fun startCapture(operationNote: String) {
        if (closed) return
        _state.value = _state.value.copy(
            capturing = true,
            captureStartedAtMillis = System.currentTimeMillis(),
            operationNote = operationNote.trim(),
            error = null,
        )
    }

    @Synchronized fun stopCapture() {
        _state.value = _state.value.copy(capturing = false)
    }

    @Synchronized fun capture(
        bytes: ByteArray,
        deviceName: String,
        transport: String,
        receivePort: Int?,
    ) {
        if (closed || !_state.value.capturing) return
        if (bytes.size < 2 || bytes.first() != 0xF0.toByte() || bytes.last() != 0xF7.toByte()) return
        if (bytes.size > MAX_CAPTURE_BYTES) {
            _state.value = _state.value.copy(error = "SysEx exceeds the 4 MB capture limit")
            return
        }

        val payload = bytes.copyOf()
        val operationNote = _state.value.operationNote
        val timestamp = System.currentTimeMillis()
        runCatching { writer.execute {
            runCatching {
                val id = UUID.randomUUID().toString()
                val fileName = "PC1X-${timestamp}-$id.syx"
                val payloadFile = File(directory, fileName)
                val metadataFile = File(directory, "$fileName.properties")
                val hash = sha256(payload)
                val record = SysExCaptureRecord(
                    id = id,
                    capturedAtMillis = timestamp,
                    deviceName = deviceName,
                    transport = transport,
                    receivePort = receivePort,
                    operationNote = operationNote,
                    byteCount = payload.size,
                    sha256 = hash,
                    fileName = fileName,
                )
                payloadFile.writeBytes(payload)
                writeMetadata(metadataFile, record)
                _state.value = _state.value.copy(records = listOf(record) + _state.value.records, error = null)
            }.onFailure { error ->
                _state.value = _state.value.copy(error = "Could not save SysEx capture: ${error.message ?: "storage error"}")
            }
        } }.onFailure { error ->
            _state.value = _state.value.copy(
                error = "Could not queue SysEx capture: ${error.message ?: "vault is closed"}",
            )
        }
    }

    fun payload(record: SysExCaptureRecord): ByteArray = File(directory, record.fileName).readBytes()

    fun metadata(record: SysExCaptureRecord): ByteArray {
        val text = StringWriter().also { metadataProperties(record).store(it, "PC1X Next SysEx capture metadata") }.toString()
        return text.toByteArray(Charsets.UTF_8)
    }

    fun export(record: SysExCaptureRecord, uri: Uri, metadata: Boolean, context: Context): Result<Unit> = runCatching {
        val bytes = if (metadata) metadata(record) else payload(record)
        context.contentResolver.openOutputStream(uri, "wt").use { output ->
            requireNotNull(output) { "Unable to open the selected export destination" }
            output.write(bytes)
            output.flush()
        }
    }

    @Synchronized override fun close() {
        if (closed) return
        closed = true
        stopCapture()
        writer.shutdown()
    }

    private fun loadRecords(): List<SysExCaptureRecord> = directory.listFiles()
        ?.filter { it.name.endsWith(".syx.properties") }
        ?.mapNotNull { metadataFile ->
            runCatching {
                val properties = Properties().apply { metadataFile.inputStream().use(::load) }
                val fileName = properties.getProperty("fileName") ?: return@runCatching null
                val payloadFile = File(directory, fileName)
                if (!payloadFile.isFile) return@runCatching null
                val expectedHash = properties.getProperty("sha256") ?: return@runCatching null
                if (sha256(payloadFile.readBytes()) != expectedHash) return@runCatching null
                SysExCaptureRecord(
                    id = properties.getProperty("id") ?: return@runCatching null,
                    capturedAtMillis = properties.getProperty("capturedAtMillis")?.toLongOrNull() ?: return@runCatching null,
                    deviceName = properties.getProperty("deviceName").orEmpty(),
                    transport = properties.getProperty("transport").orEmpty(),
                    receivePort = properties.getProperty("receivePort")?.toIntOrNull(),
                    operationNote = properties.getProperty("operationNote").orEmpty(),
                    byteCount = properties.getProperty("byteCount")?.toIntOrNull() ?: return@runCatching null,
                    sha256 = expectedHash,
                    fileName = fileName,
                )
            }.getOrNull()
        }
        ?.sortedByDescending { it.capturedAtMillis }
        .orEmpty()

    private fun writeMetadata(file: File, record: SysExCaptureRecord) {
        file.writer(Charsets.UTF_8).use { metadataProperties(record).store(it, "PC1X Next SysEx capture metadata") }
    }

    private fun metadataProperties(record: SysExCaptureRecord) = Properties().apply {
        setProperty("format", "PC1X-NEXT-SYSEX-CAPTURE-1")
        setProperty("id", record.id)
        setProperty("capturedAtMillis", record.capturedAtMillis.toString())
        setProperty("deviceName", record.deviceName)
        setProperty("transport", record.transport)
        record.receivePort?.let { setProperty("receivePort", it.toString()) }
        setProperty("operationNote", record.operationNote)
        setProperty("byteCount", record.byteCount.toString())
        setProperty("sha256", record.sha256)
        setProperty("fileName", record.fileName)
    }

    private fun sha256(bytes: ByteArray): String = MessageDigest.getInstance("SHA-256")
        .digest(bytes)
        .joinToString("") { "%02x".format(it) }

    companion object {
        const val MAX_CAPTURE_BYTES = 4 * 1024 * 1024
    }
}
