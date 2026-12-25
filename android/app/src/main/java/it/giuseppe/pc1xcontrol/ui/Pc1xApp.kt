package it.giuseppe.pc1xcontrol.ui

import androidx.activity.compose.BackHandler
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import android.net.Uri
import androidx.compose.foundation.background
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.Button
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.FilledTonalButton
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Surface
import androidx.compose.material3.Slider
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.nativeCanvas
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.platform.LocalDensity
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import it.giuseppe.pc1xcontrol.model.ConnectionStatus
import it.giuseppe.pc1xcontrol.model.MidiDeviceSummary
import it.giuseppe.pc1xcontrol.model.MidiLogEntry
import it.giuseppe.pc1xcontrol.model.MidiPort
import it.giuseppe.pc1xcontrol.pc1x.Pc1xController
import it.giuseppe.pc1xcontrol.pc1x.SysExCaptureRecord
import it.giuseppe.pc1xcontrol.pc1x.SysExVaultState
import it.giuseppe.pc1xcontrol.pc1x.SysExFrameInspector
import it.giuseppe.pc1xcontrol.pc1x.ExperimentalProgramInspector
import it.giuseppe.pc1xcontrol.pc1x.ExperimentalFxInspector
import it.giuseppe.pc1xcontrol.pc1x.ExperimentalFxReport
import it.giuseppe.pc1xcontrol.pc1x.ExperimentalKeymapInspector
import it.giuseppe.pc1xcontrol.pc1x.ObservedSolarLeadFrames
import it.giuseppe.pc1xcontrol.pc1x.ExperimentalDspInspector
import it.giuseppe.pc1xcontrol.pc1x.ResearchProgramCodec
import it.giuseppe.pc1xcontrol.pc1x.ResearchProgramImport
import it.giuseppe.pc1xcontrol.pc1x.LocalProgramBackup
import it.giuseppe.pc1xcontrol.pc1x.AndroidResearchProgramImporter
import it.giuseppe.pc1xcontrol.pc1x.AndroidResearchDiffReader
import it.giuseppe.pc1xcontrol.pc1x.ResearchDiffModel
import it.giuseppe.pc1xcontrol.midi.RxDiagnosticView
import it.giuseppe.pc1xcontrol.pc1x.ResearchTransferStatus
import it.giuseppe.pc1xcontrol.pc1x.PresetBank
import it.giuseppe.pc1xcontrol.pc1x.LibraryPreset
import it.giuseppe.pc1xcontrol.pc1x.LibraryPresetStore
import it.giuseppe.pc1xcontrol.pc1x.CurrentPc1xSoundTrials
import it.giuseppe.pc1xcontrol.pc1x.MidiControl
import it.giuseppe.pc1xcontrol.pc1x.SolarLeadTuning
import it.giuseppe.pc1xcontrol.pc1x.ArpDivision
import it.giuseppe.pc1xcontrol.pc1x.ArpPattern
import it.giuseppe.pc1xcontrol.pc1x.ArpPreset
import it.giuseppe.pc1xcontrol.pc1x.ArpPresets
import it.giuseppe.pc1xcontrol.pc1x.KeyboardZone
import it.giuseppe.pc1xcontrol.pc1x.RangeLearnPhase
import it.giuseppe.pc1xcontrol.pc1x.RangeLearnState
import it.giuseppe.pc1xcontrol.pc1x.ZoneMode
import it.giuseppe.pc1xcontrol.pc1x.ZoneTemplates
import it.giuseppe.pc1xcontrol.pc1x.midiNoteName
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import kotlinx.coroutines.delay
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

@Composable
internal fun Pc1xApp(controller: Pc1xController, inspection: SoundInspectionViewModel) {
    val state by controller.state.collectAsStateWithLifecycle()
    val vaultState by controller.sysExVault.state.collectAsStateWithLifecycle()
    val rangeLearnState by controller.rangeLearnState.collectAsStateWithLifecycle()
    val researchTransferStatus by controller.researchTransferStatus.collectAsStateWithLifecycle()
    val midiStartupState by controller.midiStartupState.collectAsStateWithLifecycle()
    val rxDiagnostics by controller.rxDiagnostics.collectAsStateWithLifecycle()
    var programText by remember { mutableStateOf("0") }
    var currentProgram by remember { mutableStateOf(0) }
    var channel by remember { mutableStateOf(1) }
    var sendFeedback by remember { mutableStateOf<String?>(null) }
    var showAdvanced by rememberSaveable { mutableStateOf(false) }
    var showMonitor by remember { mutableStateOf(false) }
    var showAllSounds by rememberSaveable { mutableStateOf(true) }
    var selectedBank by rememberSaveable { mutableStateOf(0) }
    var currentBank by remember { mutableStateOf(0) }
    var libraryPresets by remember { mutableStateOf(PresetBank.personal) }
    var demoMode by remember { mutableStateOf(false) }
    var demoRun by remember { mutableStateOf(0) }
    var demoPlaying by remember { mutableStateOf(false) }
    val initialArpPreset = ArpPresets.museStyles.first()
    var arpPreset by remember { mutableStateOf(initialArpPreset) }
    var arpBpmText by remember { mutableStateOf(initialArpPreset.bpm.toString()) }
    var arpDivision by remember { mutableStateOf(initialArpPreset.division) }
    var arpPattern by remember { mutableStateOf(initialArpPreset.pattern) }
    var arpOctaves by remember { mutableStateOf(initialArpPreset.octaves) }
    var arpGateText by remember { mutableStateOf(initialArpPreset.gate.toString()) }
    var arpLatch by remember { mutableStateOf(initialArpPreset.latch) }
    var keyboardZones by remember { mutableStateOf(ZoneTemplates.threeWaySplit()) }
    var zonesRunning by remember { mutableStateOf(false) }
    var advancedTab by rememberSaveable { mutableStateOf("ZONES") }
    var arpRunning by remember { mutableStateOf(false) }
    var exportTarget by remember { mutableStateOf<Pair<SysExCaptureRecord, Boolean>?>(null) }
    var exportFeedback by remember { mutableStateOf<String?>(null) }
    var importedProgram by remember { mutableStateOf<ResearchProgramImport.Result?>(null) }
    var importLoading by remember { mutableStateOf(false) }
    var importGeneration by remember { mutableIntStateOf(0) }
    val context = LocalContext.current
    val fxCatalogJson = remember(context) {
        runCatching {
            context.assets.open("pc1x-program-common-fx-observed.json")
                .bufferedReader(Charsets.UTF_8).use { it.readText() }
        }.getOrNull()
    }
    val importScope = rememberCoroutineScope()
    val diffModel = remember { ResearchDiffModel() }
    var diffState by remember { mutableStateOf(diffModel.state) }
    var diffLoading by remember { mutableStateOf(false) }
    var diffGeneration by remember { mutableIntStateOf(0) }
    val showSoundInspection = !showAllSounds && showAdvanced && advancedTab == "SOUND INSPECTOR"
    BackHandler(enabled = showSoundInspection) { advancedTab = "PARAMETERS" }
    val lifecycleOwner = LocalLifecycleOwner.current
    DisposableEffect(lifecycleOwner) {
        val observer = LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_STOP) {
                if (zonesRunning || arpRunning || demoPlaying) {
                    sendFeedback = "Performance stopped when the app left the foreground"
                }
                zonesRunning = false
                arpRunning = false
                demoPlaying = false
            }
        }
        lifecycleOwner.lifecycle.addObserver(observer)
        onDispose { lifecycleOwner.lifecycle.removeObserver(observer) }
    }
    LaunchedEffect(context) {
        libraryPresets = LibraryPresetStore(context).load()
    }
    val exportPayload = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("application/octet-stream")) { uri ->
        val target = exportTarget
        if (uri != null && target != null) exportFeedback = controller.sysExVault.export(target.first, uri, target.second, context)
            .fold({ "Exported ${target.first.fileName}" }, { "Export failed: ${it.message}" })
        exportTarget = null
    }
    val exportMetadata = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("text/plain")) { uri ->
        val target = exportTarget
        if (uri != null && target != null) exportFeedback = controller.sysExVault.export(target.first, uri, target.second, context)
            .fold({ "Exported metadata for ${target.first.fileName}" }, { "Export failed: ${it.message}" })
        exportTarget = null
    }
    val importProgram = rememberLauncherForActivityResult(LocalOpenDocument()) { uri ->
        val request = ++importGeneration
        importedProgram = null
        importLoading = uri != null
        if (uri != null) importScope.launch {
            val result = withContext(Dispatchers.IO) { AndroidResearchProgramImporter.read(context.contentResolver, uri) }
            if (request == importGeneration) { importedProgram = result; importLoading = false }
        }
    }
    fun loadDiff(uri: Uri?, side: ResearchDiffModel.Side) {
        if (uri == null) return
        val request = ++diffGeneration
        diffLoading = true
        importScope.launch {
            val result = withContext(Dispatchers.IO) { AndroidResearchDiffReader.read(context.contentResolver, uri) }
            if (request == diffGeneration) {
                diffState = when (result) {
                    is AndroidResearchDiffReader.Result.Success -> diffModel.select(side, result.bytes)
                    is AndroidResearchDiffReader.Result.Error -> diffModel.fail(side, result.message)
                }
                diffLoading = false
            }
        }
    }
    val diffPickerA = rememberLauncherForActivityResult(LocalOpenDocument()) { uri -> loadDiff(uri, ResearchDiffModel.Side.A) }
    val diffPickerB = rememberLauncherForActivityResult(LocalOpenDocument()) { uri -> loadDiff(uri, ResearchDiffModel.Side.B) }
    val inspectionPicker = rememberLauncherForActivityResult(LocalOpenDocument()) { uri ->
        inspection.select(context.applicationContext.contentResolver, uri)
    }

    LaunchedEffect(demoRun) {
        if (demoRun > 0) {
            demoPlaying = true
            delay(5_900)
            demoPlaying = false
        }
    }

    LaunchedEffect(rangeLearnState) {
        if (rangeLearnState.phase == RangeLearnPhase.COMPLETE) {
            val zoneId = rangeLearnState.zoneId
            val low = rangeLearnState.lowNote
            val high = rangeLearnState.highNote
            if (zoneId != null && low != null && high != null) {
                keyboardZones = keyboardZones.map { zone ->
                    if (zone.id == zoneId) zone.copy(lowNote = low, highNote = high) else zone
                }
                sendFeedback = "Zone $zoneId range learned: ${midiNoteName(low)}–${midiNoteName(high)}"
            }
        }
    }

    MaterialTheme(
        colorScheme = androidx.compose.material3.darkColorScheme(
            primary = Color(0xFF70D7FF),
            secondary = Color(0xFFFFB45C),
            background = Color(0xFF0D1117),
            surface = Color(0xFF161D26),
        ),
    ) {
        Surface(Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
            Column(
                modifier = Modifier.fillMaxSize().padding(
                    horizontal = if (showAllSounds) 22.dp else 16.dp,
                    vertical = if (showAllSounds) 18.dp else 8.dp,
                )
                    .then(
                        if (showAllSounds || (showAdvanced && advancedTab == "ZONES")) Modifier
                        else Modifier.verticalScroll(rememberScrollState())
                    ),
                verticalArrangement = Arrangement.spacedBy(if (showAllSounds) 14.dp else 8.dp),
            ) {
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
                    Column {
                        Text("PC1X Next", style = if (showAllSounds) MaterialTheme.typography.headlineMedium else MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold, color = MaterialTheme.colorScheme.primary)
                        if (showAllSounds) Text("Performance Control", color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(7.dp)) {
                        StatusDot(state.status)
                        Text(when {
                            state.transmitReady -> "CONNECTED"
                            state.receiveReady -> "RX ONLY"
                            else -> "OFFLINE"
                        }, fontWeight = FontWeight.Bold)
                    }
                }
                Card(Modifier.fillMaxWidth(), shape = RoundedCornerShape(18.dp)) {
                    Row(Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = if (showAllSounds) 8.dp else 5.dp), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.SpaceBetween) {
                        if (showAllSounds) Column {
                            Text(state.selectedDevice?.name ?: "No MIDI interface", fontWeight = FontWeight.SemiBold)
                            Text("${state.transport}  ·  IN ${if (state.receiveReady) "OK" else "—"}  ·  OUT ${if (state.transmitReady) "OK" else "—"}", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        } else Text(
                            "${state.selectedDevice?.name ?: "No MIDI interface"}  ·  IN ${if (state.receiveReady) "OK" else "—"}  ·  OUT ${if (state.transmitReady) "OK" else "—"}",
                            fontWeight = FontWeight.SemiBold,
                        )
                        // Zones have an independent channel selector for every part.
                        if (showAllSounds || advancedTab != "ZONES") {
                            ChannelMenu(channel, onSelected = { channel = it }, compact = true)
                        }
                    }
                }

                if (showAllSounds) {
                    Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.SpaceBetween) {
                        Column {
                            Text(if (demoMode) "DEMO MODE" else "PROGRAM MODE", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.primary)
                            Text(if (demoMode) "Performance showcases" else "Bank → page → sound", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
                        }
                        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            FilledTonalButton(
                                onClick = { demoMode = false },
                                shape = RoundedCornerShape(10.dp),
                                colors = ButtonDefaults.filledTonalButtonColors(containerColor = if (!demoMode) Color(0xFF164C5C) else Color(0xFF202A36)),
                            ) { Text("PROGRAMS", fontWeight = FontWeight.Bold) }
                            FilledTonalButton(
                                onClick = { demoMode = true },
                                shape = RoundedCornerShape(10.dp),
                                colors = ButtonDefaults.filledTonalButtonColors(containerColor = if (demoMode) Color(0xFF164C5C) else Color(0xFF202A36)),
                            ) { Text("DEMO MODE", fontWeight = FontWeight.Bold) }
                            OutlinedButton(
                                onClick = { showAllSounds = false; showAdvanced = true },
                                shape = RoundedCornerShape(10.dp),
                            ) { Text("ADVANCED", fontWeight = FontWeight.Bold) }
                        }
                    }
                    if (demoMode) {
                        DemoModeCard(
                            modifier = Modifier.weight(1f),
                            enabled = state.transmitReady,
                            playing = demoPlaying,
                            onPlay = {
                                val preset = libraryPresets.firstOrNull { it.name == "Rudess Lead" } ?: libraryPresets.firstOrNull()
                                if (preset == null) {
                                    sendFeedback = "Add a sound to My Library first"
                                    return@DemoModeCard
                                }
                                sendFeedback = controller.playRudessDemo(channel, preset).fold(
                                    {
                                        demoRun += 1
                                        "Playing Rudess Lead Showcase"
                                    },
                                    { "Demo failed: ${it.message}" },
                                )
                            },
                            onStop = {
                                demoPlaying = false
                                sendFeedback = controller.stopDemo().fold(
                                    { "Demo stopped" },
                                    { "Stop failed: ${it.message}" },
                                )
                            },
                        )
                    } else {
                        AllSoundsCard(
                            modifier = Modifier.weight(1f),
                            bank = selectedBank,
                            activeBank = currentBank,
                            selectedProgram = currentProgram,
                            libraryPresets = libraryPresets,
                            enabled = state.transmitReady,
                            onBankSelected = { selectedBank = it },
                            onLibraryChanged = { updated ->
                                libraryPresets = updated
                                LibraryPresetStore(context).save(updated)
                            },
                            onProgramSelected = { bank, program ->
                                selectedBank = bank
                                currentBank = bank
                                currentProgram = program
                                programText = program.toString()
                                sendFeedback = if (!state.transmitReady) {
                                    "Selected locally · connect MIDI OUT to send"
                                } else if (bank == 8) {
                                    val preset = libraryPresets.firstOrNull { it.slot == program }
                                    if (preset == null) {
                                        "My Library slot is empty"
                                    } else {
                                        controller.recallLibraryPreset(channel, preset).fold(
                                            { preset.name },
                                            { "Send failed: ${it.message}" },
                                        )
                                    }
                                } else {
                                    controller.changeProgram(channel, 0, bank, program).fold(
                                        { "${bankName(bank)} · ${programName(bank, program)}" },
                                        { "Send failed: ${it.message}" },
                                    )
                                }
                            },
                        )
                    }
                } else {
                    AdvancedHeader(
                        selectedTab = advancedTab,
                        onTabSelected = { advancedTab = it; sendFeedback = null },
                        onBack = { showAllSounds = true; showAdvanced = false },
                    )
                }

                if (!showAllSounds && showAdvanced && advancedTab == "SOUND DESIGN") SoundDesignBriefPanel()
                if (!showAllSounds && showAdvanced && advancedTab == "SOUND TEST") {
                    TwoSoundTrialPanel(
                        original = CurrentPc1xSoundTrials.original,
                        newSound = CurrentPc1xSoundTrials.newSound,
                    )
                }
                if (!showAllSounds && showAdvanced && advancedTab == "PARAMETERS") {
                    OutlinedButton(onClick = { advancedTab = "SOUND INSPECTOR" }, modifier = Modifier.fillMaxWidth()) {
                        Text("ISPEZIONE TIMBRO")
                    }
                    ParameterCatalogPanel(
                        importedSession = (importedProgram as? ResearchProgramImport.Result.Success)?.session,
                        inspectionReport = inspection.state.report,
                    )
                }
                if (showSoundInspection) {
                    SoundInspectionPanel(
                        state = inspection.state,
                        loading = inspection.loading,
                        onOpen = { inspectionPicker.launch(arrayOf("application/json", "text/plain", "application/octet-stream")) },
                        onBack = { advancedTab = "PARAMETERS" },
                    )
                }
                if (!showAllSounds && showAdvanced && advancedTab == "ABOUT") {
                    val phase = RxDiagnosticView.from(midiStartupState, state).phase.name.replace('_', ' ')
                    AboutDiagnosticsPanel(phase)
                }
                if (!showAllSounds && showAdvanced && advancedTab == "MIDI SETUP") AdvancedControlsCard(
                    programText, enabled = state.transmitReady, onProgramChanged = { programText = it },
                    onSend = {
                        val p = programText.toIntOrNull()
                        sendFeedback = if (p == null || p !in 0..127) "Enter a program from 0 to 127" else controller.changeProgram(channel, p).fold({ "Program $p sent" }, { "Send failed: ${it.message}" })
                    },
                    connectionContent = { ConnectionCard(state.status, state.devices, state.selectedDeviceId, state.selectedDevice?.receivePorts.orEmpty(), state.selectedDevice?.transmitPorts.orEmpty(), state.selectedReceivePort, state.selectedTransmitPort, state.error, controller::selectDevice, controller::selectReceivePort, controller::selectTransmitPort) },
                )
                if (!showAllSounds && showAdvanced && advancedTab == "MIDI SETUP") {
                    MidiReceiveOnlyOptInPanel(
                        state = midiStartupState,
                        receiveReady = state.receiveReady,
                        onConnect = { controller.requestReceiveOnlyMidi() },
                        onDisconnect = controller::disconnectMidi,
                    )
                    RxDiagnosticsPanel(RxDiagnosticView.from(midiStartupState, state), rxDiagnostics, controller::resetRxDiagnostics)
                    PassiveMidiInventoryPanel()
                }
                if (!showAllSounds && showAdvanced && advancedTab == "SYSEX") SysExVaultCard(
                    state = vaultState,
                    receiveReady = state.receiveReady,
                    transmitReady = state.transmitReady,
                    researchStatus = researchTransferStatus,
                    onResearchRestore = controller::restoreResearchUser001,
                    onResearchObserved3s = controller::sendObservedResearchUser0013s,
                    onResearchFxProbe = controller::sendResearchFxProbe,
                    onResearchKeymapProbe = controller::sendResearchKeymapProbe,
                    onResearchAmpProbe = controller::sendResearchAmpProbe,
                    onResearchFilterProbe = controller::sendResearchAudibleFilterProbe,
                    onResearchResonanceProbe = controller::sendResearchResonanceProbe,
                    onResearchMultiFieldProbe = controller::sendResearchAudibleBatchProbe,
                    exportFeedback = exportFeedback,
                    fxCatalogJson = fxCatalogJson,
                    onStartCapture = controller.sysExVault::startCapture,
                    onStopCapture = controller.sysExVault::stopCapture,
                    onCompare = { first, second -> compareSysEx(controller.sysExVault.payload(first), controller.sysExVault.payload(second)) },
                    onInspect = { record -> inspectSysEx(controller.sysExVault.payload(record), fxCatalogJson) },
                    onDecodeResearch = { record -> runCatching { ResearchProgramCodec.frame(controller.sysExVault.payload(record)) }.getOrNull() },
                    importedProgram = importedProgram,
                    importLoading = importLoading,
                    onImport = { importProgram.launch(arrayOf("*/*")) },
                    onClearImport = { importGeneration++; importedProgram = null; importLoading = false },
                    diffContent = {
                        SyntheticHistoryPanel()
                        ResearchDiffPanel(diffState, diffLoading,
                            onSelect = { side -> if (side == ResearchDiffModel.Side.A) diffPickerA.launch(arrayOf("*/*")) else diffPickerB.launch(arrayOf("*/*")) },
                            onCompare = { diffState = diffModel.compare() },
                            onClear = { diffGeneration++; diffLoading = false; diffState = diffModel.clear() })
                    },
                    onExportPayload = { record ->
                        exportTarget = record to false
                        exportPayload.launch(record.fileName)
                    },
                    onExportMetadata = { record ->
                        exportTarget = record to true
                        exportMetadata.launch("${record.fileName}.properties")
                    },
                )
                if (!showAllSounds && showAdvanced && advancedTab == "ZONES") ZoneManagerCard(
                    modifier = Modifier.weight(1f),
                    zones = keyboardZones,
                    rangeLearnState = rangeLearnState,
                    running = zonesRunning,
                    enabled = state.receiveReady && state.transmitReady,
                    onZonesChanged = {
                        keyboardZones = it
                        if (rangeLearnState.phase != RangeLearnPhase.INACTIVE) controller.cancelRangeLearn()
                    },
                    onLearnRange = controller::beginRangeLearn,
                    onCancelLearn = controller::cancelRangeLearn,
                    onApply = {
                        val arpZone = keyboardZones.firstOrNull { it.enabled && it.mode == ZoneMode.ARPEGGIATOR }
                        val bpm = arpBpmText.toIntOrNull()
                        val gate = arpGateText.toIntOrNull()
                        if (arpZone != null && (bpm == null || bpm !in 30..300 || gate == null || gate !in 10..100)) {
                            sendFeedback = "Check Arpeggiator BPM and Gate values"
                        } else {
                            if (arpZone != null) controller.arpeggiator.configure(
                                arpZone.channel, bpm!!, arpDivision, arpPattern, arpOctaves, gate!!, arpLatch,
                            )
                            sendFeedback = controller.startZones(keyboardZones).fold(
                                {
                                    zonesRunning = true
                                    arpRunning = arpZone != null
                                    controller.acknowledgeRangeLearn()
                                    if (arpZone != null) "Arp Left + Lead Right active" else "Keyboard zones active"
                                },
                                {
                                    zonesRunning = false
                                    arpRunning = false
                                    "Zone start failed: ${it.message}"
                                },
                            )
                        }
                    },
                    onStop = { controller.stopZones(); controller.cancelRangeLearn(); zonesRunning = false; arpRunning = false; sendFeedback = "Keyboard zones stopped" },
                )
                if (!showAllSounds && showAdvanced && advancedTab == "ARPEGGIATOR") ArpeggiatorCard(
                    enabled = state.receiveReady && state.transmitReady,
                    feedback = sendFeedback,
                    bpmText = arpBpmText,
                    division = arpDivision,
                    pattern = arpPattern,
                    octaves = arpOctaves,
                    gateText = arpGateText,
                    latch = arpLatch,
                    preset = arpPreset,
                    running = arpRunning,
                    onBpmChanged = { arpBpmText = it },
                    onDivisionChanged = { arpDivision = it },
                    onPatternChanged = { arpPattern = it },
                    onOctavesChanged = { arpOctaves = it },
                    onGateChanged = { arpGateText = it },
                    onLatchChanged = { arpLatch = it },
                    onPresetSelected = { selected ->
                        arpPreset = selected
                        arpBpmText = selected.bpm.toString()
                        arpDivision = selected.division
                        arpPattern = selected.pattern
                        arpOctaves = selected.octaves
                        arpGateText = selected.gate.toString()
                        arpLatch = selected.latch
                    },
                    onStart = {
                        val bpm = arpBpmText.toIntOrNull()
                        val gate = arpGateText.toIntOrNull()
                        val zoneArpChannel = keyboardZones.firstOrNull { it.enabled && it.mode == ZoneMode.ARPEGGIATOR }?.channel
                        if (zonesRunning && zoneArpChannel == null) {
                            sendFeedback = "Assign an ARP zone or stop Zones first"
                        } else if (bpm != null && bpm in 30..300 && gate != null && gate in 10..100) {
                            controller.arpeggiator.configure(zoneArpChannel ?: channel, bpm, arpDivision, arpPattern, arpOctaves, gate, arpLatch)
                            controller.arpeggiator.start()
                            arpRunning = true
                            sendFeedback = "Arpeggiator running"
                        } else sendFeedback = "BPM must be between 30 and 300"
                    },
                    onStop = { controller.arpeggiator.stop(); arpRunning = false; sendFeedback = "Arpeggiator stopped" },
                )
                if (!showAllSounds && advancedTab == "MIDI SETUP") {
                    OutlinedButton(onClick = { showMonitor = !showMonitor }, modifier = Modifier.fillMaxWidth().height(48.dp)) { Text(if (showMonitor) "HIDE MIDI MONITOR" else "SHOW MIDI MONITOR") }
                }
                if (!showAllSounds && advancedTab == "MIDI SETUP" && showMonitor) {
                    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) { Text("MIDI Monitor", fontWeight = FontWeight.Bold); TextButton(onClick = controller::clearLog) { Text("CLEAR") } }
                    LazyColumn(Modifier.fillMaxWidth().weight(1f), verticalArrangement = Arrangement.spacedBy(8.dp)) { items(state.log, key = { it.id }) { LogEntry(it) } }
                } else if (!showAllSounds) Spacer(Modifier.height(16.dp))
            }
        }
    }
}

@Composable
private fun SysExVaultCard(
    state: SysExVaultState,
    receiveReady: Boolean,
    transmitReady: Boolean,
    researchStatus: ResearchTransferStatus,
    onResearchRestore: ((Result<Unit>) -> Unit) -> Unit,
    onResearchObserved3s: ((Result<Unit>) -> Unit) -> Unit,
    onResearchFxProbe: ((Result<Unit>) -> Unit) -> Unit,
    onResearchKeymapProbe: ((Result<Unit>) -> Unit) -> Unit,
    onResearchAmpProbe: ((Result<Unit>) -> Unit) -> Unit,
    onResearchFilterProbe: ((Result<Unit>) -> Unit) -> Unit,
    onResearchResonanceProbe: ((Result<Unit>) -> Unit) -> Unit,
    onResearchMultiFieldProbe: ((Result<Unit>) -> Unit) -> Unit,
    exportFeedback: String?,
    fxCatalogJson: String?,
    onStartCapture: (String) -> Unit,
    onStopCapture: () -> Unit,
    onCompare: (SysExCaptureRecord, SysExCaptureRecord) -> String,
    onInspect: (SysExCaptureRecord) -> SysExInspectionView,
    onDecodeResearch: (SysExCaptureRecord) -> ResearchProgramCodec.Decoded?,
    importedProgram: ResearchProgramImport.Result?,
    importLoading: Boolean,
    onImport: () -> Unit,
    onClearImport: () -> Unit,
    diffContent: @Composable () -> Unit,
    onExportPayload: (SysExCaptureRecord) -> Unit,
    onExportMetadata: (SysExCaptureRecord) -> Unit,
) {
    val localContext = LocalContext.current
    var operationNote by remember { mutableStateOf("PC1X Program dump") }
    var backupFeedback by remember { mutableStateOf("") }
    var firstId by remember { mutableStateOf<String?>(null) }
    var secondId by remember { mutableStateOf<String?>(null) }
    var comparison by remember { mutableStateOf<String?>(null) }
    var inspection by remember { mutableStateOf<SysExInspectionView?>(null) }
    var researchDecoded by remember { mutableStateOf<ResearchProgramCodec.Decoded?>(null) }
    var researchDialog by remember { mutableStateOf(false) }
    var researchSend3s by remember { mutableStateOf(false) }
    var researchProbe by remember { mutableStateOf(false) }
    var researchKeymap by remember { mutableStateOf(false) }
    var researchAmp by remember { mutableStateOf(false) }
    var researchFilter by remember { mutableStateOf(false) }
    var researchResonance by remember { mutableStateOf(false) }
    var researchMultiField by remember { mutableStateOf(false) }
    var researchBusy by remember { mutableStateOf(false) }
    var researchFeedback by remember { mutableStateOf<String?>(null) }
    val saveOriginalBackup = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("application/json")) { uri ->
        val session = (importedProgram as? ResearchProgramImport.Result.Success)?.session
        if (uri != null && session != null) {
            backupFeedback = runCatching {
                val json = LocalProgramBackup.encode(session)
                localContext.contentResolver.openOutputStream(uri)?.bufferedWriter(Charsets.UTF_8)?.use { it.write(json) }
                    ?: error("Selected backup destination is unavailable")
                "Original bytes saved to the location you selected. Model, OS and slots remain UNKNOWN."
            }.getOrElse { "Could not save a verified local backup. Original file was not changed." }
        } else if (uri == null) backupFeedback = "Local backup cancelled."
    }
    val first = state.records.firstOrNull { it.id == firstId }
    val second = state.records.firstOrNull { it.id == secondId }

    if (researchDialog) {
        AlertDialog(
            onDismissRequest = { researchDialog = false },
            title = { Text("User 001 research transfer") },
            text = { Text("Confirm this is your research PC1X, Global Device ID is 0, and User 001 is the Solar Lead test slot. This sends ${if (researchMultiField) "one generated layer 1 candidate with eight changes, including larger candidate filter and resonance changes (PC1X meanings unverified)" else if (researchResonance) "one generated layer 1 resonance candidate change (EC to ED; PC1X meaning unverified)" else if (researchFilter) "one isolated layer 1 filter candidate change (F4 to 00; PC1X meaning unverified)" else if (researchAmp) "one generated layer 1 Amp candidate change (6 to 5; PC1X meaning unverified)" else if (researchKeymap) "one generated layer 1 keymap ID change (174 to 177, already used by layer 3)" else if (researchProbe) "one generated intermediate FX code (0x10; displayed time unknown)" else if (researchSend3s) "the exact previously captured 3.0s dump" else "the exact original 1.9s dump"} and replaces that slot. ${if (researchAmp || researchFilter || researchResonance || researchMultiField) "A fresh original dump must be captured in this session. " else ""}Re-select User 001 and capture a new dump to verify it.") },
            confirmButton = { TextButton(onClick = {
                researchDialog = false
                researchBusy = true
                researchFeedback = "Sending User 001 ${if (researchMultiField) "audible batch probe" else if (researchResonance) "resonance probe" else if (researchFilter) "filter probe" else if (researchAmp) "Amp probe" else if (researchKeymap) "keymap probe" else if (researchProbe) "FX probe" else if (researchSend3s) "3.0s" else "1.9s"} dump…"
                val send = if (researchMultiField) onResearchMultiFieldProbe else if (researchResonance) onResearchResonanceProbe else if (researchFilter) onResearchFilterProbe else if (researchAmp) onResearchAmpProbe else if (researchKeymap) onResearchKeymapProbe else if (researchProbe) onResearchFxProbe else if (researchSend3s) onResearchObserved3s else onResearchRestore
                send { result ->
                    researchBusy = false
                    researchFeedback = result.fold(
                        { "Transfer handed to Android. Re-select User 001 and capture a new dump to verify." },
                        { "Transfer failed or may be partial: ${it.message}. Reconnect and inspect User 001." },
                    )
                }
            }) { Text(if (researchMultiField) "SEND AUDIBLE BATCH" else if (researchResonance) "SEND RESONANCE PROBE" else if (researchFilter) "SEND FILTER PROBE" else if (researchAmp) "SEND AMP PROBE" else if (researchKeymap) "SEND KEYMAP PROBE" else if (researchProbe) "SEND FX PROBE" else if (researchSend3s) "SEND 3.0s" else "SEND 1.9s") } },
            dismissButton = { TextButton(onClick = { researchDialog = false }) { Text("CANCEL") } },
        )
    }

    Card(
        Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(18.dp),
        colors = androidx.compose.material3.CardDefaults.cardColors(containerColor = Color(0xFF151D27)),
    ) {
        Column(Modifier.fillMaxWidth().padding(14.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
                Column {
                    Text("SYSEX CAPTURE VAULT", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.primary)
                    Text("Raw object dumps · ${state.records.size} saved", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
                }
                Text(if (state.capturing) "● CAPTURING" else "READY", color = if (state.capturing) Color(0xFFFFB454) else MaterialTheme.colorScheme.onSurfaceVariant, fontWeight = FontWeight.Bold)
            }
            UsageGuide("1. Connect PC1X MIDI OUT to interface MIDI IN. 2. Tap CAPTURE SYSEX. 3. On the PC1X, run Save/Dump for one object. 4. Stop capture, then inspect or compare files. Current CH345 captures may be corrupted; do not restore them.")
            diffContent()
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically) {
                OutlinedButton(onClick = onImport, enabled = !importLoading) { Text("OPEN LOCAL PROGRAM") }
                if (importedProgram is ResearchProgramImport.Result.Success) {
                    OutlinedButton(onClick = {
                        val name = importedProgram.program.name?.replace(Regex("[^A-Za-z0-9_-]"), "-") ?: "PC1X-Program"
                        saveOriginalBackup.launch("$name-original-local-backup.json")
                    }) { Text("SAVE LOCAL BACKUP") }
                }
                if (importedProgram != null || importLoading) TextButton(onClick = onClearImport) { Text("CLEAR") }
                Text(if (importLoading) "Reading…" else "Experimental · read-only", style = MaterialTheme.typography.bodySmall)
            }
            Text("Opens a local file, not a MIDI capture. Accepted format does not establish PC1X compatibility.", style = MaterialTheme.typography.bodySmall)
            when (val imported = importedProgram) {
                is ResearchProgramImport.Result.Success -> {
                    OfflineEditPreview(imported.session)
                    val importedFxEvidence = remember(imported.session, fxCatalogJson) {
                        fxCatalogJson?.let { catalog ->
                            ExperimentalFxInspector.inspect(
                                imported.session.originalBytesForLocalBackup(),
                                catalog,
                            )
                        }
                    }
                    val importedFxUnavailable = when {
                        importedFxEvidence != null -> null
                        fxCatalogJson == null ->
                            "FX reference catalog unavailable; no labels are applied and the FX fields remain UNKNOWN."
                        else ->
                            "FX reference comparison unavailable for this imported frame; no labels are applied and the FX fields remain UNKNOWN."
                    }
                    ResearchLayerView(
                        decoded = imported.program,
                        fxEvidence = importedFxEvidence,
                        fxEvidenceUnavailable = importedFxUnavailable,
                    )
                    Text("Backup saves only the validated original frame to the SAF location you choose. It is not a modified Program and cannot be sent from this feature.", style = MaterialTheme.typography.bodySmall)
                }
                is ResearchProgramImport.Result.Error -> Text(imported.message, color = MaterialTheme.colorScheme.error)
                null -> Unit
            }
            if (backupFeedback.isNotEmpty()) Text(backupFeedback, style = MaterialTheme.typography.bodySmall)
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically) {
                OutlinedTextField(
                    value = operationNote,
                    onValueChange = { operationNote = it.take(120) },
                    modifier = Modifier.weight(1f),
                    label = { Text("Capture note") },
                    singleLine = true,
                    enabled = !state.capturing,
                )
                Button(
                    onClick = { if (state.capturing) onStopCapture() else onStartCapture(operationNote) },
                    enabled = state.capturing || receiveReady,
                    modifier = Modifier.height(56.dp),
                ) { Text(if (state.capturing) "STOP CAPTURE" else "CAPTURE SYSEX") }
            }
            if (!receiveReady) Text("MIDI IN is offline. Connect the interface to capture dumps.", color = Color(0xFFFFD28A), style = MaterialTheme.typography.bodySmall)
            if (it.giuseppe.pc1xcontrol.BuildConfig.DEBUG) {
                Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    OutlinedButton(onClick = { researchMultiField = false; researchResonance = false; researchFilter = false; researchAmp = false; researchKeymap = true; researchProbe = false; researchSend3s = false; researchDialog = true }, enabled = receiveReady && transmitReady && state.capturing && !researchBusy && researchStatus !in listOf(ResearchTransferStatus.Queued, ResearchTransferStatus.Sending, ResearchTransferStatus.Waiting)) {
                        Text("USER 001 → KEYMAP PROBE")
                    }
                    OutlinedButton(onClick = { researchMultiField = false; researchResonance = false; researchFilter = false; researchAmp = false; researchKeymap = false; researchProbe = true; researchSend3s = false; researchDialog = true }, enabled = receiveReady && transmitReady && state.capturing && !researchBusy && researchStatus !in listOf(ResearchTransferStatus.Queued, ResearchTransferStatus.Sending, ResearchTransferStatus.Waiting)) {
                        Text("USER 001 → FX PROBE")
                    }
                    OutlinedButton(onClick = { researchMultiField = false; researchResonance = false; researchFilter = false; researchAmp = false; researchKeymap = false; researchProbe = false; researchSend3s = true; researchDialog = true }, enabled = receiveReady && transmitReady && state.capturing && !researchBusy && researchStatus !in listOf(ResearchTransferStatus.Queued, ResearchTransferStatus.Sending, ResearchTransferStatus.Waiting)) {
                        Text("USER 001 → 3.0s")
                    }
                    OutlinedButton(onClick = { researchMultiField = false; researchResonance = false; researchFilter = false; researchAmp = false; researchKeymap = false; researchProbe = false; researchSend3s = false; researchDialog = true }, enabled = receiveReady && transmitReady && state.capturing && !researchBusy && researchStatus !in listOf(ResearchTransferStatus.Queued, ResearchTransferStatus.Sending, ResearchTransferStatus.Waiting)) {
                        Text("USER 001 → 1.9s")
                    }
                    researchFeedback?.let { Text(it, Modifier.weight(1f), style = MaterialTheme.typography.bodySmall) }
                }
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    OutlinedButton(
                        onClick = { researchMultiField = false; researchResonance = false; researchFilter = false; researchAmp = true; researchKeymap = false; researchProbe = false; researchSend3s = false; researchDialog = true },
                        enabled = receiveReady && transmitReady && state.capturing && !researchBusy && researchStatus !in listOf(ResearchTransferStatus.Queued, ResearchTransferStatus.Sending, ResearchTransferStatus.Waiting),
                    ) { Text("USER 001 → AMP PROBE") }
                    OutlinedButton(
                        onClick = { researchMultiField = false; researchResonance = false; researchFilter = true; researchAmp = false; researchKeymap = false; researchProbe = false; researchSend3s = false; researchDialog = true },
                        enabled = receiveReady && transmitReady && state.capturing && !researchBusy && researchStatus !in listOf(ResearchTransferStatus.Queued, ResearchTransferStatus.Sending, ResearchTransferStatus.Waiting),
                    ) { Text("USER 001 → ISOLATED FILTER") }
                    OutlinedButton(
                        onClick = { researchMultiField = false; researchResonance = true; researchFilter = false; researchAmp = false; researchKeymap = false; researchProbe = false; researchSend3s = false; researchDialog = true },
                        enabled = receiveReady && transmitReady && state.capturing && !researchBusy && researchStatus !in listOf(ResearchTransferStatus.Queued, ResearchTransferStatus.Sending, ResearchTransferStatus.Waiting),
                    ) { Text("USER 001 → RESONANCE PROBE") }
                }
                OutlinedButton(
                    onClick = { researchMultiField = true; researchResonance = false; researchFilter = false; researchAmp = false; researchKeymap = false; researchProbe = false; researchSend3s = false; researchDialog = true },
                    enabled = receiveReady && transmitReady && state.capturing && !researchBusy && researchStatus !in listOf(ResearchTransferStatus.Queued, ResearchTransferStatus.Sending, ResearchTransferStatus.Waiting),
                ) { Text("USER 001 → AUDIBLE BATCH") }
                val replyText = when (researchStatus) {
                    ResearchTransferStatus.Idle -> null
                    ResearchTransferStatus.Queued -> "Transfer queued; waiting for the MIDI worker…"
                    ResearchTransferStatus.Sending -> "Sending the research dump…"
                    ResearchTransferStatus.Waiting -> "Waiting for a matching device response…"
                    ResearchTransferStatus.PossibleAccept -> "Device response resembles acceptance. Re-select User 001 and compare a new dump."
                    is ResearchTransferStatus.PossibleReject -> "Device response resembles rejection (code ${researchStatus.code}). Do not assume restore succeeded."
                    ResearchTransferStatus.ConflictingReplies -> "Conflicting device responses. Restore is unverified; inspect User 001 and compare a new dump."
                    ResearchTransferStatus.Timeout -> "No matching response within 10 seconds. Restore is unverified; compare a new dump."
                    is ResearchTransferStatus.Failed -> "Transfer failed or may be partial: ${researchStatus.message}"
                }
                replyText?.let { Text(it, style = MaterialTheme.typography.bodySmall, color = Color(0xFFFFD28A)) }
            }
            state.error?.let { Text(it, color = MaterialTheme.colorScheme.error, style = MaterialTheme.typography.bodySmall) }
            if (state.records.size >= 2) {
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically) {
                    val records = state.records
                    ArpMenu("DUMP A", first?.let { "${shortTimestamp(it.capturedAtMillis)} · ${it.byteCount} B" } ?: "Select dump", records, { "${shortTimestamp(it.capturedAtMillis)} · ${it.byteCount} B" }, { firstId = it.id; comparison = null; inspection = onInspect(it); researchDecoded = onDecodeResearch(it) }, Modifier.weight(1f))
                    ArpMenu("DUMP B", second?.let { "${shortTimestamp(it.capturedAtMillis)} · ${it.byteCount} B" } ?: "Select dump", records, { "${shortTimestamp(it.capturedAtMillis)} · ${it.byteCount} B" }, { secondId = it.id; comparison = null }, Modifier.weight(1f))
                    Button(onClick = { if (first != null && second != null) comparison = onCompare(first, second) }, enabled = first != null && second != null, modifier = Modifier.height(56.dp)) { Text("COMPARE") }
                }
                comparison?.let { Surface(shape = RoundedCornerShape(8.dp), color = Color(0xFF202A36)) { Text(it, Modifier.fillMaxWidth().padding(10.dp), style = MaterialTheme.typography.bodySmall, fontFamily = FontFamily.Monospace) } }
            }
            inspection?.let { result ->
                Surface(shape = RoundedCornerShape(8.dp), color = Color(0xFF202A36)) {
                    Column(Modifier.fillMaxWidth().padding(10.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                        Text("DUMP INSPECTOR\n${result.summary}", style = MaterialTheme.typography.bodySmall, fontFamily = FontFamily.Monospace)
                        result.fx?.let { FxEvidencePanel(it) }
                    }
                }
            }
            researchDecoded?.let { ResearchLayerView(it) }
            if (state.records.isEmpty()) {
                Text("No dumps captured yet. Captures are stored privately on this tablet; export a .syx file and its .properties metadata when ready.", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            } else {
                Text("SAVED CAPTURES", style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.primary)
                state.records.take(12).forEach { record ->
                    Surface(shape = RoundedCornerShape(10.dp), color = Color(0xFF202A36)) {
                        Column(Modifier.fillMaxWidth().padding(10.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                            Text(record.operationNote.ifBlank { "Untitled capture" }, fontWeight = FontWeight.Bold, maxLines = 1)
                            Text("${shortTimestamp(record.capturedAtMillis)} · ${record.byteCount} bytes · ${record.deviceName} · ${record.transport}", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant, maxLines = 1)
                            Text("SHA-256  ${record.sha256}", style = MaterialTheme.typography.labelSmall, fontFamily = FontFamily.Monospace, maxLines = 1)
                            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                TextButton(onClick = { inspection = onInspect(record); researchDecoded = onDecodeResearch(record) }) { Text("INSPECT FRAME") }
                                TextButton(onClick = { onExportPayload(record) }) { Text("EXPORT .SYX") }
                                TextButton(onClick = { onExportMetadata(record) }) { Text("EXPORT METADATA") }
                            }
                        }
                    }
                }
                if (state.records.size > 12) Text("Showing the 12 most recent captures. All ${state.records.size} remain saved.", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
            exportFeedback?.let { Text(it, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.secondary) }
            Text("General restore remains locked. Debug User 001 tests use hash-locked captures and research probes. Readback is required after each transfer.", style = MaterialTheme.typography.bodySmall, color = Color(0xFFFFD28A))
        }
    }
}

private fun shortTimestamp(timestamp: Long): String =
    SimpleDateFormat("MM-dd HH:mm:ss", Locale.US).format(Date(timestamp))

private fun compareSysEx(first: ByteArray, second: ByteArray): String {
    if (first.contentEquals(second)) return "IDENTICAL · ${first.size} bytes · SHA-256 matches"
    val common = minOf(first.size, second.size)
    val differences = (0 until common).filter { first[it] != second[it] }
    val firstOffset = differences.firstOrNull()
    val preview = differences.take(8).joinToString { offset ->
        "%04X:%02X→%02X".format(offset, first[offset].toInt() and 0xFF, second[offset].toInt() and 0xFF)
    }
    val lengthText = if (first.size == second.size) "same length" else "length ${first.size}→${second.size}"
    val firstText = firstOffset?.let { "first difference @0x%04X".format(it) } ?: "common bytes match"
    return "DIFFERENT · $lengthText · $firstText" + if (preview.isNotEmpty()) " · $preview" else ""
}

private data class SysExInspectionView(
    val summary: String,
    val fx: ExperimentalFxReport?,
)

private fun inspectSysEx(bytes: ByteArray, catalogJson: String?): SysExInspectionView {
    val report = SysExFrameInspector.inspect(bytes)
    val experimental = ExperimentalProgramInspector.inspect(bytes)
    val fx = catalogJson?.let { ExperimentalFxInspector.inspect(bytes, it) }
    val keymaps = ExperimentalKeymapInspector.inspect(bytes)
    val dsp = ExperimentalDspInspector.inspect(bytes)
    val interpretation = if (experimental == null) {
        "EXPERIMENTAL PROGRAM VALUES: unsupported or invalid dump"
    } else {
        val lines = mutableListOf(
            "EXPERIMENTAL PROGRAM VALUES · ${experimental.name}",
            "Mod Wheel: ${experimental.modWheel}   Knob C: ${experimental.knobC}   Knob D: ${experimental.knobD}",
            "SW2: ${experimental.sw2}   SW4: ${experimental.sw4}",
        )
        ObservedSolarLeadFrames.identify(bytes)?.let { known ->
            lines += "OBSERVED USER 001 · ${known.label}"
            lines += known.detail
        }
        if (keymaps != null) {
            lines += "KEYMAP CANDIDATES · historical PC2 names"
            keymaps.chunked(2).forEach { pair ->
                lines += pair.joinToString("  |  ") { item ->
                    "L${item.layer} ${item.id} ${item.name ?: "unmapped"}"
                }
            }
        }
        if (dsp != null) {
            lines += "DSP CANDIDATES · raw IDs; meaning depends on algorithm"
            dsp.forEach { layer ->
                val functions = layer.functionIds.joinToString(" / ")
                lines += "L${layer.layer} Alg ${layer.algorithmId}: $functions"
            }
        }
        if (catalogJson == null) lines += "FX reference catalog unavailable; no FX labels applied."
        else if (fx == null) lines += "FX reference comparison unavailable; no FX labels applied."
        lines += "Candidate sum: ${if (experimental.candidateSumMatches) "matches" else "does not match"} (experimental, not a validated checksum)"
        lines += "Read-only hypothesis · original bytes unchanged"
        lines.joinToString("\n")
    }
    val summary = (listOf(interpretation, "") + listOf(
        "framing=${if (report.validFraming) "valid" else "invalid"}",
        "7-bit data=${if (report.validSevenBitData) "valid" else "CORRUPTED"}",
        "first invalid offset=${report.firstInvalidDataOffset?.let { "0x%04X".format(it) } ?: "none"}",
        "bytes=${report.byteCount}",
        "manufacturer=${report.manufacturerDescription}",
        "payloadOffset=${report.payloadOffset ?: "unknown"}",
        "payloadBytes=${report.payloadLength}",
        "preview=${report.hexPreview}",
    )).joinToString("\n")
    return SysExInspectionView(summary, fx)
}

@Composable
private fun ZoneManagerCard(
    modifier: Modifier = Modifier,
    zones: List<KeyboardZone>,
    rangeLearnState: RangeLearnState,
    running: Boolean,
    enabled: Boolean,
    onZonesChanged: (List<KeyboardZone>) -> Unit,
    onLearnRange: (Int) -> Unit,
    onCancelLearn: () -> Unit,
    onApply: () -> Unit,
    onStop: () -> Unit,
) {
    fun replace(updated: KeyboardZone) = onZonesChanged(zones.map { if (it.id == updated.id) updated else it })
    Card(
        modifier.fillMaxWidth(),
        shape = RoundedCornerShape(18.dp),
        colors = androidx.compose.material3.CardDefaults.cardColors(containerColor = Color(0xFF151D27)),
    ) {
        Column(Modifier.fillMaxSize().padding(10.dp), verticalArrangement = Arrangement.SpaceBetween) {
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
                Column {
                    Text("KEYBOARD ZONES", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.primary)
                    Text("Split, layer and arpeggiated parts", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
                }
                Surface(
                    modifier = Modifier.weight(1f).padding(horizontal = 14.dp).height(50.dp),
                    shape = RoundedCornerShape(10.dp),
                    color = Color(0xFF0E151E),
                ) {
                    KeyboardZoneMap(zones)
                }
                Text(if (running) "● ACTIVE" else "STOPPED", color = if (running) Color(0xFF62D68A) else MaterialTheme.colorScheme.onSurfaceVariant, fontWeight = FontWeight.Bold)
            }
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                FilledTonalButton(onClick = { onZonesChanged(ZoneTemplates.fullKeyboard()) }, enabled = !running, modifier = Modifier.weight(1f).height(42.dp)) { Text("FULL RANGE") }
                FilledTonalButton(onClick = { onZonesChanged(ZoneTemplates.twoWaySplit()) }, enabled = !running, modifier = Modifier.weight(1f).height(42.dp)) { Text("2 ZONES") }
                FilledTonalButton(onClick = { onZonesChanged(ZoneTemplates.threeWaySplit()) }, enabled = !running, modifier = Modifier.weight(1f).height(42.dp)) { Text("3 ZONES") }
                FilledTonalButton(onClick = { onZonesChanged(ZoneTemplates.arpLeftLeadRight()) }, enabled = !running, modifier = Modifier.weight(1f).height(42.dp)) { Text("ARP LEFT") }
            }
            zones.chunked(2).forEach { zoneRow ->
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    zoneRow.forEach { zone ->
                        Surface(Modifier.weight(1f), shape = RoundedCornerShape(12.dp), color = Color(0xFF202A36)) {
                            Column(Modifier.padding(horizontal = 9.dp, vertical = 5.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                                Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                    val learningThisZone = rangeLearnState.zoneId == zone.id &&
                                        rangeLearnState.phase in listOf(RangeLearnPhase.WAITING_LOW, RangeLearnPhase.WAITING_HIGH)
                                    OutlinedButton(
                                        onClick = { replace(zone.copy(enabled = !zone.enabled)) },
                                        enabled = !running,
                                        modifier = Modifier.width(82.dp).height(40.dp),
                                        contentPadding = PaddingValues(horizontal = 4.dp),
                                        colors = ButtonDefaults.outlinedButtonColors(contentColor = if (zone.enabled) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurfaceVariant),
                                    ) { Text(if (zone.enabled) "Z${zone.id} ON" else "Z${zone.id} OFF", maxLines = 1) }
                                    Column(Modifier.weight(1f)) {
                                        Text(zone.name, fontWeight = FontWeight.Bold, maxLines = 1)
                                        Text(
                                            "${midiNoteName(zone.lowNote)}–${midiNoteName(zone.highNote)} · ${programName(zone.bankLsb, zone.program)}",
                                            style = MaterialTheme.typography.bodySmall,
                                            color = MaterialTheme.colorScheme.secondary,
                                            maxLines = 1,
                                        )
                                    }
                                    OutlinedButton(
                                        onClick = { if (learningThisZone) onCancelLearn() else onLearnRange(zone.id) },
                                        enabled = !running && enabled,
                                        modifier = Modifier.width(78.dp).height(40.dp),
                                        contentPadding = PaddingValues(horizontal = 4.dp),
                                        colors = ButtonDefaults.outlinedButtonColors(
                                            contentColor = if (learningThisZone) MaterialTheme.colorScheme.secondary else MaterialTheme.colorScheme.primary,
                                        ),
                                    ) { Text(if (learningThisZone) "CANCEL" else "LEARN", style = MaterialTheme.typography.labelSmall, maxLines = 1) }
                                    ZoneModeMenu(zone.mode, { replace(zone.copy(mode = it)) }, enabled = !running)
                                    ChannelMenu(zone.channel, { replace(zone.copy(channel = it)) }, compact = true, enabled = !running)
                                }
                                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                                    ZoneNumberField("LOW", zone.lowNote, 0..127, Modifier.weight(1f), enabled = !running) { value -> if (value <= zone.highNote) replace(zone.copy(lowNote = value)) }
                                    ZoneNumberField("HIGH", zone.highNote, 0..127, Modifier.weight(1f), enabled = !running) { value -> if (value >= zone.lowNote) replace(zone.copy(highNote = value)) }
                                    ZoneNumberField("PROGRAM", zone.program, 0..127, Modifier.weight(1f), enabled = !running) { replace(zone.copy(program = it)) }
                                    ZoneNumberField("TRANSPOSE", zone.transpose, -48..48, Modifier.weight(1f), enabled = !running) { replace(zone.copy(transpose = it)) }
                                }
                            }
                        }
                    }
                    if (zoneRow.size < 2) Spacer(Modifier.weight(1f))
                }
            }
            val helperText = when (rangeLearnState.phase) {
                RangeLearnPhase.WAITING_LOW -> "ZONE ${rangeLearnState.zoneId} RANGE LEARN · Press the lowest key on the PC1X"
                RangeLearnPhase.WAITING_HIGH -> "Low key ${midiNoteName(rangeLearnState.firstNote ?: 0)} captured · Now press the highest key"
                RangeLearnPhase.COMPLETE -> "Range captured: ${midiNoteName(rangeLearnState.lowNote ?: 0)}–${midiNoteName(rangeLearnState.highNote ?: 0)} · Ready to start"
                RangeLearnPhase.INACTIVE -> "Choose a layout, edit zones, then press START ZONES. Use LEARN and press the low then high key to set a range."
            }
            val learning = rangeLearnState.phase != RangeLearnPhase.INACTIVE
            if (learning) Surface(shape = RoundedCornerShape(10.dp), color = Color(0xFF123442)) {
                Text(helperText, modifier = Modifier.padding(10.dp), style = MaterialTheme.typography.bodySmall, color = if (learning) MaterialTheme.colorScheme.primary else Color(0xFFFFD28A), maxLines = 1)
            }
            UsageGuide("Choose a layout, enable zones and set channel, Program and Direct / Arp. Edit LOW/HIGH or use LEARN. Before START: press PC1X GLOBAL, use the right cursor to reach Local Control, turn Alpha Wheel to Off. Set On again to play directly without the app.")
            Button(
                onClick = if (running) onStop else onApply,
                enabled = running || enabled,
                modifier = Modifier.fillMaxWidth().height(52.dp),
            ) { Text(if (running) "STOP ZONES" else "START ZONES") }
        }
    }
}

@Composable
private fun KeyboardZoneMap(zones: List<KeyboardZone>) {
    val labelSize = with(LocalDensity.current) { 9.sp.toPx() }
    val zoneColors = listOf(
        Color(0xFF22B8CF),
        Color(0xFFFFB454),
        Color(0xFF9B7BFF),
        Color(0xFF62D68A),
    )
    Canvas(Modifier.fillMaxSize().padding(horizontal = 8.dp, vertical = 5.dp)) {
        val firstNote = 21
        val lastNote = 108
        val blackPitchClasses = setOf(1, 3, 6, 8, 10)
        fun isBlack(note: Int) = note % 12 in blackPitchClasses
        val whiteNotes = (firstNote..lastNote).filterNot(::isBlack)
        val whiteWidth = size.width / whiteNotes.size
        val blackWidth = whiteWidth * 0.62f
        val keyboardTop = size.height * 0.58f
        val keyboardHeight = size.height - keyboardTop

        fun noteLeft(note: Int): Float {
            val clamped = note.coerceIn(firstNote, lastNote)
            if (!isBlack(clamped)) return whiteNotes.indexOf(clamped) * whiteWidth
            val whitesBefore = whiteNotes.count { it < clamped }
            return whitesBefore * whiteWidth - blackWidth / 2f
        }

        fun noteRight(note: Int): Float = if (isBlack(note.coerceIn(firstNote, lastNote))) {
            noteLeft(note) + blackWidth
        } else {
            noteLeft(note) + whiteWidth
        }

        whiteNotes.forEachIndexed { index, _ ->
            val x = index * whiteWidth
            drawRect(Color(0xFFE9EEF4), Offset(x, keyboardTop), Size(whiteWidth, keyboardHeight))
            drawLine(Color(0xFF596473), Offset(x, keyboardTop), Offset(x, size.height), 1f)
        }
        drawLine(Color(0xFF596473), Offset(size.width, keyboardTop), Offset(size.width, size.height), 1f)
        (firstNote..lastNote).filter(::isBlack).forEach { note ->
            drawRect(
                Color(0xFF111820),
                Offset(noteLeft(note), keyboardTop),
                Size(blackWidth, keyboardHeight * 0.62f),
            )
        }

        val bandHeight = keyboardTop / 4f
        zones.filter { it.enabled }.forEach { zone ->
            val left = noteLeft(zone.lowNote)
            val right = noteRight(zone.highNote)
            val top = (zone.id - 1) * bandHeight + 1f
            val color = if (zone.mode == ZoneMode.MUTED) Color(0xFF69727D) else zoneColors[zone.id - 1]
            drawRoundRect(
                color = color.copy(alpha = 0.88f),
                topLeft = Offset(left, top),
                size = Size((right - left).coerceAtLeast(2f), bandHeight - 2f),
                cornerRadius = androidx.compose.ui.geometry.CornerRadius(4f, 4f),
            )
            if (right - left > 52f) {
                drawContext.canvas.nativeCanvas.drawText(
                    "Z${zone.id} ${zone.mode.label}",
                    left + 5f,
                    top + bandHeight * 0.72f,
                    android.graphics.Paint().apply {
                        this.color = android.graphics.Color.WHITE
                        textSize = labelSize
                        isAntiAlias = true
                        typeface = android.graphics.Typeface.DEFAULT_BOLD
                    },
                )
            }
        }
    }
}

@Composable
private fun ZoneModeMenu(mode: ZoneMode, onSelected: (ZoneMode) -> Unit, enabled: Boolean = true) {
    var expanded by remember { mutableStateOf(false) }
    Box(Modifier.width(92.dp)) {
        OutlinedButton(
            onClick = { expanded = true },
            enabled = enabled,
            modifier = Modifier.fillMaxWidth().height(40.dp),
            contentPadding = PaddingValues(horizontal = 4.dp),
        ) {
            Text(mode.label, maxLines = 1)
        }
        DropdownMenu(expanded = expanded, onDismissRequest = { expanded = false }) {
            listOf(ZoneMode.DIRECT, ZoneMode.ARPEGGIATOR).forEach { option ->
                DropdownMenuItem(
                    text = { Text(option.label) },
                    onClick = { expanded = false; onSelected(option) },
                )
            }
        }
    }
}

@Composable
private fun ZoneNumberField(label: String, value: Int, range: IntRange, modifier: Modifier = Modifier, enabled: Boolean = true, onValid: (Int) -> Unit) {
    OutlinedTextField(
        value = value.toString(),
        onValueChange = { text -> text.toIntOrNull()?.takeIf { it in range }?.let(onValid) },
        // Leave enough vertical room for the floating label and the tablet's
        // enlarged system font. A compact 52/56 dp field clips the digits.
        modifier = modifier.height(68.dp),
        label = { Text(label, maxLines = 1) },
        singleLine = true,
        enabled = enabled,
        keyboardOptions = KeyboardOptions(keyboardType = if (range.first < 0) KeyboardType.Number else KeyboardType.Number),
    )
}

@Composable
private fun AdvancedHeader(selectedTab: String, onTabSelected: (String) -> Unit, onBack: () -> Unit) {
    Card(
        Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(18.dp),
        colors = androidx.compose.material3.CardDefaults.cardColors(containerColor = Color(0xFF142A35)),
    ) {
        BoxWithConstraints(Modifier.fillMaxWidth()) {
            val compact = maxWidth < 900.dp
            val tabs = listOf("PARAMETERS", "ABOUT", "ZONES", "ARPEGGIATOR", "SOUND TEST", "MIDI SETUP", "SYSEX")
            val rows = if (compact) tabs.chunked(3) else listOf(tabs)
            Column(
                Modifier.fillMaxWidth().padding(horizontal = 14.dp, vertical = 8.dp),
                verticalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                Row(
                    Modifier.fillMaxWidth(),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.SpaceBetween,
                ) {
                    Column(Modifier.weight(1f).padding(end = 8.dp)) {
                        Text("ADVANCED CONTROL", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.primary)
                        Text(
                            when (selectedTab) {
                                "ZONES" -> "Keyboard splits and layers"
                                "ARPEGGIATOR" -> "Rhythmic performance"
                                "SYSEX" -> "Capture and compare object dumps"
                                "SOUND DESIGN" -> "Describe a sound"
                                "SOUND TEST" -> "Original versus new Program · gated"
                                "PARAMETERS" -> "Program parameters · read-only"
                                  "SOUND INSPECTOR" -> "Ispezione timbro · sola lettura"
                                else -> "MIDI configuration and diagnostics"
                            },
                            style = MaterialTheme.typography.titleMedium,
                            fontWeight = FontWeight.Bold,
                            maxLines = 1,
                        )
                    }
                    OutlinedButton(onClick = onBack, shape = RoundedCornerShape(10.dp), modifier = Modifier.height(44.dp)) {
                        Text("PROGRAMS")
                    }
                }
                rows.forEach { rowTabs ->
                    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                        rowTabs.forEach { tab ->
                            FilledTonalButton(
                                onClick = { onTabSelected(tab) },
                                colors = ButtonDefaults.filledTonalButtonColors(containerColor = if (selectedTab == tab) Color(0xFF176078) else Color(0xFF202A36)),
                                shape = RoundedCornerShape(10.dp),
                                modifier = Modifier.weight(1f).height(44.dp),
                            ) { Text(if (tab == "PARAMETERS") "PARAMS" else tab, fontWeight = FontWeight.Bold, maxLines = 1) }
                        }
                        repeat(3 - rowTabs.size) { Spacer(Modifier.weight(1f)) }
                    }
                }
            }
        }
    }
}

private fun bankName(bank: Int): String = when (bank) {
    0 -> "Primary"
    1 -> "User"
    2 -> "Orchestra"
    3 -> "Expansion"
    4 -> "Gen MIDI"
    6 -> "Secondary"
    8 -> "My Library"
    else -> "Bank $bank"
}

private fun pageLabel(bank: Int, page: Int): String {
    val labels = when (bank) {
        0 -> listOf("PIANOS", "E-PIANOS", "KEYS/CLAV", "ORG/BRASS", "STRINGS", "VOX/LEAD", "GTR/BASS", "DRUM/PERC")
        2 -> listOf("STRINGS", "WOODWINDS", "BRASS", "ENSEMBLES", "CHOIR/HARP", "GUITARS", "ORCH/PERC", "PERCUSSION")
        4 -> listOf("PIANO/KEYS", "ORGAN/GTR", "BASS", "STRINGS", "BRASS", "REEDS", "SYNTHS", "PADS/FX")
        6 -> listOf("PIANOS", "E-KEYS", "ORG/SYNTH", "BRASS/WINDS", "STRINGS/VOX", "LEADS/PADS", "GTR/BASS", "DRUM/PERC")
        8 -> List(8) { index -> "${(index * 16).toString().padStart(3, '0')}-${(index * 16 + 15).toString().padStart(3, '0')}" }
        else -> listOf("PROGRAMS 1", "PROGRAMS 2", "PROGRAMS 3", "PROGRAMS 4", "PROGRAMS 5", "PROGRAMS 6", "PROGRAMS 7", "PROGRAMS 8")
    }
    return labels.getOrElse(page) { "PROGRAMS ${page + 1}" }
}

private val primaryNames = mapOf(
    0 to "Stereo Grand", 1 to "Classic Grand", 2 to "Dynamic Grand", 3 to "Warm Grand", 4 to "Solo Grand Piano", 5 to "Concert Grand", 6 to "Mono Grand Piano", 7 to "Piano for layers", 8 to "Hard Rock Piano", 9 to "Rock Grand", 10 to "Grand Piano 440", 11 to "Mono Stage Piano", 12 to "Dyn Stage Piano", 13 to "Ragtime Piano", 14 to "Tack Piano", 15 to "Piano & Strings",
    16 to "Classic E Piano", 17 to "Serious Classic", 18 to "That 70's E Pno", 19 to "Hard E Pno", 20 to "Lounge E Piano", 21 to "Dyno My E Pno", 22 to "Soft E Piano", 23 to "Hybrid E Piano", 24 to "My Best Wurly", 25 to "Big Red Wurly", 26 to "Brkfst In Korea", 27 to "Soft Wurly", 28 to "Wurly Road", 29 to "Pearly Keys", 30 to "Digital E Piano", 31 to "Ballad E Piano",
    32 to "C3PO", 33 to "Digital E Grand", 34 to "Rock E Grand", 35 to "FantAsmAtron", 36 to "AtmAz", 37 to "Celestial Comet", 38 to "Comp Time", 39 to "Ruth Buzzy", 40 to "Clav Classic", 41 to "Touch Clav", 42 to "Dual Wah Clav", 43 to "Harpsichord", 44 to "Modrn Harpsi", 45 to "CrystalClavchd", 46 to "Accordion", 47 to "Celesta", 48 to "The Reverend's", 49 to "Ballad Of 3 Bars",
    50 to "Prog Rocker's B", 51 to "All Out Full On", 52 to "Grungy Overdrive", 53 to "Uptown Gospel", 54 to "Retro Roto", 55 to "Pipe Organ", 56 to "Big Brass", 57 to "Saxes/Trumpets", 58 to "Split Section", 59 to "Broadway Brass", 60 to "Trombones", 61 to "Bari/Tenor Sect", 62 to "Solo Tenor Sax", 63 to "Williams Brass", 64 to "Lyrical Strings", 65 to "Slow Strings", 66 to "Marcato String", 67 to "Layer Strings", 68 to "Fast Strings", 69 to "Touch Strings", 70 to "Velocity Strings", 71 to "Phantom Strings",
    72 to "Ooh><Aah", 73 to "Doo><Daa", 74 to "Baa stacc. Bop", 75 to "Doo stacc. Doop", 76 to "Daa stacc. Dot", 77 to "Scatman", 78 to "The Croons", 79 to "Cathedral Vox", 80 to "Solar Lead", 81 to "Vox Lead", 82 to "Alazawi", 83 to "Slo Wood Flute", 84 to "Groove Bass", 85 to "1/3 Pulse Bass", 86 to "Sweeper Bass", 87 to "Lowdown Bass", 88 to "Rez Aah Pad", 89 to "Crypt", 90 to "Meteor Strings", 91 to "Orch Pad", 92 to "Neptune", 93 to "Analogy", 94 to "Dream Catcher", 95 to "U Say Tomita", 96 to "Acoustic Guitar", 97 to "Strummer 12 Str", 98 to "Rich 6 String", 99 to "12 String Guitar",
    100 to "Chorus Elec Gtr", 101 to "Elec 12 String", 102 to "Jazzy Frets", 103 to "Lead Rock Gtr", 104 to "Round and Wound", 105 to "Punch Bass", 106 to "Two Finger Bass", 107 to "Dual-Tri Bass", 108 to "Clav o' Bass", 109 to "Fret Not Bass", 110 to "Upright Bass 1", 111 to "Upright Bass 2", 112 to "Studio Drums 1+2", 113 to "Studio Drums 3+4", 114 to "Ambient Rock Kit", 115 to "Coliseum Kit", 116 to "Resonant Traps", 117 to "Tripkit/Trashkit", 118 to "Beat Box", 119 to "Electro Kit", 120 to "Virtuoso Perc", 121 to "Rhythm Maker", 122 to "African Marimba", 123 to "BellsMark Tree", 124 to "Vibes", 125 to "New Fluid Vibes", 126 to "Aborigine Jam", 127 to "Drums 'n Bells",
)

private val secondaryNames = mapOf(
    0 to "Sweet Ivories", 1 to "Nice Touch Grand", 2 to "Piano Solitude", 3 to "Piano Recital", 4 to "Full Bloom Piano", 5 to "Pianetta", 6 to "Suite Piano", 11 to "Dance Piano", 12 to "Cloud Ride Piano", 13 to "Organic Piano", 14 to "Piano & Wash", 15 to "Piano & Vox Pad", 16 to "Mello E Piano", 17 to "Tines Square", 18 to "Brunch In Seoul", 19 to "Classy Roadz", 20 to "Barking Tines", 21 to "Clean and Soft", 23 to "Lotus Keys", 24 to "Soft Ballad", 25 to "'70s FM Tines", 26 to "'90s FM Ballad", 27 to "Chorus Rock Pno", 28 to "Bright Pianotone", 29 to "Family Portrait", 30 to "Digital Piano", 31 to "Mild Sheen", 32 to "Janet's Comp", 33 to "Mild Sheen", 34 to "Scrape Glass", 36 to "Push Air", 37 to "Dronin'", 38 to "Alien Salt Mine", 39 to "Imperfect Storm", 40 to "Mod Clavier", 41 to "Belly Celeste", 42 to "Harpsichordion", 46 to "Chiff Attack", 48 to "BackgroundOrgan", 49 to "Mello Tone Wheel", 50 to "Piped Organ", 51 to "Playful Piper", 52 to "Peter's Pan", 53 to "Imaginary Flute", 54 to "Bright Koreana", 55 to "Bouncin'BassBall", 56 to "Goosed Riff Sect", 57 to "Fatso Sax", 60 to "Anabrass", 61 to "Honk'n Dyn Sax", 62 to "Saxy Lush", 63 to "Classical Brass", 64 to "Fast Vtrig Rosin", 65 to "Emotional String", 66 to "Octave Strings", 67 to "Emphatic Strings", 68 to "Rosin Section", 69 to "Resolute Section", 73 to "Crystal Voices", 76 to "BIG Voices", 77 to "Bright Syn Vox", 78 to "Vox Orgel", 79 to "Vox & Strings", 80 to "Subdivide", 81 to "Rezzy Bass/Poly", 82 to "Technicolor", 85 to "Dinosaur's Lead", 86 to "Sawyer's Bomb", 88 to "Poseidon", 89 to "Analogica", 90 to "Anti Rez", 91 to "Spider's Web", 92 to "Ethereal Strings", 93 to "FreeResAhh Notch", 100 to "Twangy Guitar", 101 to "Chr Elec & Mute", 102 to "Comp Chr E Gtr", 103 to "Trashed Tubes", 104 to "Gimme The Finger", 105 to "Bright E Bass", 106 to "Bright A Bass", 107 to "Triangle Bass", 108 to "Yow Bass", 109 to "Mono Synth Bass", 110 to "400 HP Bass", 111 to "Base in Face", 112 to "Radio Kings/Rods", 113 to "Ripper Kit/Vinyl", 114 to "LA Drums/Brk Bt.", 115 to "Compact/Raw Kit", 116 to "TubeTraps/lb.der", 117 to "Acoustric/HiPKit", 118 to "Dirt/Triphop Kit", 120 to "Marimba", 121 to "Milky Way Vibes", 122 to "Percussionist", 123 to "Carnival", 124 to "Primitive Perc", 125 to "Bunch of Perc", 126 to "Perc Party", 127 to "Perc Circle",
)

private val orchestraNames = mapOf(
    0 to "Fast Violin prs", 1 to "Med Violin vib", 2 to "Slow Violin pv", 3 to "Fast Viola prs", 4 to "Med Viola prs", 5 to "Slow Viola pv", 6 to "Fast Cello prs", 7 to "Med Cello p/v", 8 to "Slow Cello vib", 9 to "Studio Cello", 10 to "Studio Bass", 11 to "Recital Bass", 12 to "Slow Bass prs", 13 to "Slow Bass vib", 14 to "Slow String Orch", 15 to "Studio Strings", 16 to "Chamber Strings", 17 to "Baroque Strings", 18 to "Intense Strings", 19 to "Staccato Strings", 20 to "Fast Tremolando", 21 to "Med Tremolando", 22 to "Slow Tremolando", 23 to "VTrig Tremolando", 24 to "Full Pizzicato", 25 to "Medium Pizzicato", 26 to "Dry Pizzicato", 27 to "Solo Flute prs", 28 to "Solo Flute vib", 29 to "sfz Ens Flute", 30 to "Solo Oboe", 31 to "Solo Oboe vib", 32 to "Ensemble Oboe", 33 to "Solo Eng Hrn prs", 34 to "English Horn vib", 35 to "Slow EngHorn prs", 36 to "Solo Clarinet", 37 to "Slow Clarinet", 38 to "Ens Clarinet", 39 to "Solo Bassoon", 40 to "Solo Bassoon vib", 41 to "Ens BassoonOboe", 42 to "Solo Dbl Reeds", 43 to "Soft Trumpet", 44 to "Slow Soft Trp", 45 to "Solo Trumpet", 46 to "Slo Hard Trumpet", 47 to "Hard Trumpet", 48 to "Solo Fr Horn", 49 to "Ensemble Fr Horn", 50 to "Fr Horn Sect 1", 51 to "Fr Horn Sect 2", 52 to "Horn Section", 53 to "Solo Trombone", 54 to "Ensemble Bone", 55 to "Solo Tuba", 56 to "sfz Orch Tuba", 57 to "Jazz Harmon Trp", 58 to "Ballad Harmon Trp", 59 to "sfz SoftTrp Sect", 60 to "St Jazz Brass sw", 61 to "sfz Jazz Brass", 62 to "Stereo Brass sw", 63 to "Orch Brass", 64 to "Orch Brass Sect", 65 to "Harmon Band", 66 to "Orch Brass Hit", 67 to "Fast Dyn Orch", 68 to "Total Orch 1", 69 to "Total Orch 2", 70 to "sfz Orch prs", 71 to "Winds & ChmbStr", 72 to "Winds & Strings", 73 to "Horns & Strings", 74 to "Woodwind Section", 75 to "Reeds & Bells", 76 to "Pizz & Timp", 77 to "Cathedral Choir", 78 to "Orch Choir", 79 to "Full Choir", 80 to "Orch Voices", 81 to "DivineInterventn", 82 to "Choir Section", 83 to "Vox & Strings", 84 to "Soft Choir", 85 to "Full Pipes", 86 to "Orch Harp", 87 to "Stereo Solo Harp", 88 to "Harp Oasis", 89 to "Under Harp", 90 to "Classical Guitar", 91 to "Silky Nylons", 92 to "Romantic Nylon", 93 to "Mando-Lute", 94 to "Orch Chimes", 95 to "Stereo Chimes", 96 to "Bells", 97 to "ChimesGlock", 98 to "Glockenspiel", 99 to "Tubular Bells", 100 to "Orch Percussion", 101 to "Orch Percussion", 102 to "Orch Timpani", 103 to "Solo Timpani", 104 to "Dynamic Timpani", 105 to "Temple Blocks", 106 to "Stereo Tam-tam", 107 to "Trap Set", 108 to "Modern Blockage", 109 to "Cage's Ensemble", 110 to "Cage's Ensemble", 111 to "New Touch Perc", 112 to "Puppet Show Perc", 113 to "Puppet Show Perc", 114 to "Pop Can Perc", 115 to "Onklungy Perc", 116 to "Skullophones", 117 to "Orch Percussion", 118 to "Metal Percussion", 119 to "Ethnic Percussion", 120 to "Orch Bells", 121 to "Orch Mallets", 122 to "Orch Blocks", 123 to "Orch Toms", 124 to "Circus Glitter", 125 to "Orch Cymbals", 126 to "Orch Kit", 127 to "Orch Percussion",
)

private val gmNames = listOf(
    "Grand Piano", "Bright Grand", "Electric Grand", "Honky Tonk Piano", "Elec Piano 1", "Elec Piano 2", "GM Harpsichord", "Clavinet", "GM Celesta", "Glockenspiel", "Music Box", "Vibraphone", "Marimba", "Xylophone", "Tubular Bells", "Dulcimer", "Drawbar Organ", "Percussion Organ", "Rock Organ", "Church Organ", "Reed Organ", "GM Accordion", "Harmonica", "Bandoneon", "Nylon Guitar", "Steel String Gtr", "Jazz Guitar", "Clean Elec Guitar", "Muted Guitar", "Overdrive Guitar", "Distortion Guitar", "Guitar Harmonics", "Acoustic Bass", "Finger Bass", "Picked Bass", "Fretless Bass", "Slap Bass 1", "Slap Bass 2", "Synth Bass 1", "Synth Bass 2", "Violin", "Viola", "Cello", "Contrabass", "Tremolo Strings", "Pizzicato Strings", "Harp", "Timpani", "String Ensemble 1", "GM Slow Strings", "Synth Strings 1", "Synth Strings 2", "Choir Aahs", "Voice Oohs", "Synth Vox", "Orchestra Hit", "Trumpet", "Trombone", "Tuba", "Muted Trumpet", "French Horn", "Brass Section", "Synth Brass 1", "Synth Brass 2", "Soprano Sax", "Alto Sax", "Tenor Sax", "Baritone Sax", "Oboe", "English Horn", "Bassoon", "Clarinet", "Piccolo", "Flute", "Recorder", "Pan Flute", "Bottle Blow", "Shakuhachi", "Whistle", "Ocarina", "Lead 1 Square", "Lead 2 Sawtooth", "Lead 3 Calliope", "Lead 4 Chiff", "Lead 5 Charang", "Lead 6 Voice", "Lead 7 Fifths", "Lead 8 Bass+Lead", "Pad 1 New Age", "Pad 2 Warm", "Pad 3 Polysynth", "Pad 4 Choir", "Pad 5 Bowed", "Pad 6 Metallic", "Pad 7 Halo", "Pad 8 Sweep", "FX 1 Rain", "FX 2 Soundtrack", "FX 3 Crystal", "FX 4 Atmosphere", "FX 5 Brightness", "FX 6 Goblins", "FX 7 Echoes", "FX 8 Sci-Fi", "Sitar", "Banjo", "Shamisen", "Koto", "Kalimba", "Bag Pipe", "Fiddle", "Shanai", "Tinkle Bell", "Agogo", "Steel Drums", "Woodblock", "Taiko Drum", "Melodic Tom", "Synth Drum", "Reverse Cymbal", "Gtr Fret Noise", "Breath Noise", "Seashore", "Bird", "Telephone", "Helicopter", "Applause", "Gunshot"
)

private fun programName(bank: Int, program: Int): String = when (bank) {
    0 -> primaryNames[program]
    6 -> secondaryNames[program]
    2 -> orchestraNames[program]
    4 -> gmNames.getOrNull(program)
    8 -> PresetBank.personal.firstOrNull { it.slot == program }?.name ?: "Empty library slot"
    else -> null
} ?: "Kurzweil ${bankName(bank)} ${program.toString().padStart(3, '0')}"

@Composable
private fun DemoModeCard(
    modifier: Modifier = Modifier,
    enabled: Boolean,
    playing: Boolean,
    onPlay: () -> Unit,
    onStop: () -> Unit,
) {
    Card(
        modifier.fillMaxWidth(),
        shape = RoundedCornerShape(18.dp),
        colors = androidx.compose.material3.CardDefaults.cardColors(containerColor = Color(0xFF151D27)),
    ) {
        Column(
            Modifier.fillMaxSize().padding(18.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp),
        ) {
            Row(
                Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Column {
                    Text("DEMO LIBRARY", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.primary)
                    Text("Performance examples", style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
                }
                Surface(shape = RoundedCornerShape(20.dp), color = if (playing) Color(0xFF164C5C) else Color(0xFF202A36)) {
                    Text(
                        if (playing) "●  PLAYING" else "1 PERFORMANCE",
                        modifier = Modifier.padding(horizontal = 14.dp, vertical = 7.dp),
                        style = MaterialTheme.typography.labelLarge,
                        color = if (playing) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.secondary,
                    )
                }
            }

            Surface(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(16.dp),
                color = Color(0xFF202A36),
            ) {
                Row(
                    Modifier.fillMaxWidth().padding(horizontal = 20.dp, vertical = 18.dp),
                    horizontalArrangement = Arrangement.spacedBy(18.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Box(
                        Modifier.width(6.dp).height(76.dp)
                            .background(MaterialTheme.colorScheme.primary, RoundedCornerShape(4.dp)),
                    )
                    Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                        Text("PROG LEAD", style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.primary)
                        Text("Rudess Lead Showcase", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
                        Text(
                            "Original 6-second phrase · Primary 080 Solar Lead · expressive pitch bends",
                            style = MaterialTheme.typography.bodyMedium,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                    Button(
                        onClick = onPlay,
                        enabled = enabled,
                        modifier = Modifier.width(170.dp).height(64.dp),
                        shape = RoundedCornerShape(14.dp),
                    ) { Text(if (playing) "↻  RESTART" else "▶  PLAY", fontWeight = FontWeight.Bold) }
                    OutlinedButton(
                        onClick = onStop,
                        enabled = enabled,
                        modifier = Modifier.width(140.dp).height(64.dp),
                        shape = RoundedCornerShape(14.dp),
                    ) { Text("■  STOP", fontWeight = FontWeight.Bold) }
                }
            }

            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                DemoInfoTile("SOUND", "Rudess Lead", Modifier.weight(1f))
                DemoInfoTile("DURATION", "6 seconds", Modifier.weight(1f))
                DemoInfoTile("EXPRESSION", "Pitch Bend + Aftertouch", Modifier.weight(1f))
            }

            Text(
                "Demos are kept separate from Program Browser. My Library contains sounds only.",
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
            UsageGuide("PLAY recalls Rudess Lead and performs an original MIDI phrase for about six seconds. STOP ends the phrase and clears held notes.")
        }
    }
}

@Composable
private fun DemoInfoTile(label: String, value: String, modifier: Modifier = Modifier) {
    Surface(modifier.height(82.dp), shape = RoundedCornerShape(14.dp), color = Color(0xFF1B2430)) {
        Column(Modifier.padding(horizontal = 18.dp, vertical = 14.dp), verticalArrangement = Arrangement.Center) {
            Text(label, style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.primary)
            Text(value, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)
        }
    }
}

@Composable
private fun UsageGuide(text: String) {
    Surface(shape = RoundedCornerShape(9.dp), color = Color(0xFF202A36)) {
        Row(Modifier.fillMaxWidth().padding(horizontal = 10.dp, vertical = 5.dp), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            Text("HOW TO", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.primary, fontWeight = FontWeight.Bold)
            Text(text, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
    }
}

@Composable
private fun AllSoundsCard(
    modifier: Modifier = Modifier,
    bank: Int,
    activeBank: Int,
    selectedProgram: Int,
    libraryPresets: List<LibraryPreset>,
    enabled: Boolean,
    onBankSelected: (Int) -> Unit,
    onLibraryChanged: (List<LibraryPreset>) -> Unit,
    onProgramSelected: (Int, Int) -> Unit,
) {
    var query by remember { mutableStateOf("") }
    var category by remember { mutableStateOf("ALL") }
    var page by remember { mutableStateOf(0) }
    var editorPreset by remember { mutableStateOf<LibraryPreset?>(null) }
    var tuningPreset by remember { mutableStateOf<LibraryPreset?>(null) }
    var creatingPreset by remember { mutableStateOf(false) }
    var showLibraryManager by remember { mutableStateOf(false) }
    val visiblePrograms = (0..127).filter { program ->
        val name = programName(bank, program)
        val matchesQuery = query.isBlank() || name.contains(query, ignoreCase = true) || program.toString().contains(query)
        val matchesCategory = category == "ALL" || (category == "STRINGS" && name.contains("string", ignoreCase = true)) || (category == "PIANO" && name.contains("piano", ignoreCase = true))
        matchesQuery && matchesCategory
    }
    val pageCount = ((visiblePrograms.size + 15) / 16).coerceAtLeast(1)
    val pagePrograms = visiblePrograms.drop(page * 16).take(16)
    Card(modifier.fillMaxWidth(), shape = RoundedCornerShape(18.dp), colors = androidx.compose.material3.CardDefaults.cardColors(containerColor = Color(0xFF151D27))) {
        Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
                Column {
                    Text("PROGRAM BROWSER", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.primary)
                    Text(
                        if (bank == 8) "My Library · ${libraryPresets.size} sounds · ${128 - libraryPresets.size} available slots"
                        else "${bankName(bank)} · ${visiblePrograms.size} sounds",
                        style = MaterialTheme.typography.titleMedium,
                        fontWeight = FontWeight.Bold,
                    )
                }
                Column(horizontalAlignment = Alignment.End) {
                    Text("CURRENT SOUND", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    Text(
                        if (activeBank == 8) libraryPresets.firstOrNull { it.slot == selectedProgram }?.name ?: "Empty library slot"
                        else programName(activeBank, selectedProgram),
                        style = MaterialTheme.typography.titleMedium,
                        fontWeight = FontWeight.Bold,
                        color = MaterialTheme.colorScheme.secondary,
                    )
                    Text("${bankName(activeBank)} · ${selectedProgram.toString().padStart(3, '0')}", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
            }
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                listOf(0, 2, 4, 6, 8).forEach { value ->
                    FilledTonalButton(onClick = { onBankSelected(value) }, modifier = Modifier.weight(1f).height(52.dp), shape = RoundedCornerShape(12.dp), colors = ButtonDefaults.filledTonalButtonColors(containerColor = if (bank == value) Color(0xFF164C5C) else Color(0xFF242E3B))) {
                        Text(bankName(value), maxLines = 1, style = MaterialTheme.typography.bodyMedium, fontWeight = FontWeight.SemiBold)
                    }
                }
            }
            if (!enabled) {
                Text("OFFLINE BROWSING · selection stays local; MIDI OUT is required to change the keyboard sound", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
            BoxWithConstraints(Modifier.fillMaxWidth()) {
                val columns = if (maxWidth < 700.dp) 4 else 8
                val pages = (0 until pageCount.coerceAtMost(8)).toList()
                Column(verticalArrangement = Arrangement.spacedBy(5.dp)) {
                    pages.chunked(columns).forEach { row ->
                        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(5.dp), verticalAlignment = Alignment.CenterVertically) {
                            row.forEach { index ->
                                FilledTonalButton(onClick = { page = index }, modifier = Modifier.weight(1f).height(56.dp), contentPadding = PaddingValues(horizontal = 4.dp, vertical = 3.dp), shape = RoundedCornerShape(9.dp), colors = ButtonDefaults.filledTonalButtonColors(containerColor = if (page == index) Color(0xFF164C5C) else Color(0xFF202A36))) {
                                    Column(horizontalAlignment = Alignment.CenterHorizontally) {
                                        Text("${index + 1}", fontWeight = FontWeight.Bold)
                                        Text(pageLabel(bank, index), style = MaterialTheme.typography.labelSmall, maxLines = 1)
                                    }
                                }
                            }
                            repeat(columns - row.size) { Spacer(Modifier.weight(1f)) }
                        }
                    }
                }
            }
            if (bank == 8) {
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.End) {
                    OutlinedButton(onClick = { showLibraryManager = true }, shape = RoundedCornerShape(10.dp)) {
                        Text("ADD / EDIT SOUNDS")
                    }
                }
            }
            BoxWithConstraints(Modifier.fillMaxWidth()) {
              val soundColumns = 4
              Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                pagePrograms.chunked(soundColumns).forEach { row ->
                    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                        row.forEach { program ->
                            val knownName = if (bank == 8) libraryPresets.firstOrNull { it.slot == program }?.name ?: "Empty library slot" else programName(bank, program)
                            val available = bank != 8 || libraryPresets.any { it.slot == program }
                            FilledTonalButton(onClick = { onProgramSelected(bank, program) }, enabled = available, modifier = Modifier.weight(1f).height(72.dp), shape = RoundedCornerShape(10.dp), colors = ButtonDefaults.filledTonalButtonColors(containerColor = if (bank == activeBank && program == selectedProgram) Color(0xFF164C5C) else Color(0xFF202A36))) {
                                Column(horizontalAlignment = Alignment.CenterHorizontally) {
                                    Text(program.toString().padStart(3, '0'), style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
                                    Text(if (available) knownName else "EMPTY", style = MaterialTheme.typography.bodySmall, fontWeight = FontWeight.SemiBold, maxLines = 1, overflow = androidx.compose.ui.text.style.TextOverflow.Ellipsis)
                                }
                            }
                        }
                        repeat(soundColumns - row.size) { Spacer(Modifier.weight(1f)) }
                    }
                }
              }
            }
        }
    }
    if (showLibraryManager) {
        AlertDialog(
            onDismissRequest = { showLibraryManager = false },
            title = { Text("My Library") },
            text = {
                Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    Text("TUNE adjusts supported Solar Lead sounds; EDIT changes the full recipe. Select a sound in the browser to play it.", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    if (libraryPresets.isEmpty()) Text("No personal sounds yet")
                    LazyColumn(Modifier.height(360.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                      items(libraryPresets.sortedBy { it.slot }, key = { it.slot }) { preset ->
                        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.SpaceBetween) {
                            Column(Modifier.weight(1f)) {
                                Text("${preset.slot.toString().padStart(3, '0')}  ${preset.name}", fontWeight = FontWeight.SemiBold)
                                Text("${bankName(preset.bankLsb)} ${preset.program.toString().padStart(3, '0')}", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                            }
                            if (SolarLeadTuning.isSupported(preset)) {
                                TextButton(onClick = { tuningPreset = preset; showLibraryManager = false }) { Text("TUNE") }
                            }
                            TextButton(onClick = { editorPreset = preset; showLibraryManager = false }) { Text("EDIT") }
                        }
                      }
                    }
                }
            },
            confirmButton = { TextButton(onClick = { showLibraryManager = false; creatingPreset = true }) { Text("ADD SOUND") } },
            dismissButton = { TextButton(onClick = { showLibraryManager = false }) { Text("CLOSE") } },
        )
    }
    tuningPreset?.let { preset ->
        SolarLeadTuningDialog(
            preset = preset,
            onDismiss = { tuningPreset = null },
            onSave = { updated ->
                onLibraryChanged(libraryPresets.map { if (it.slot == updated.slot) updated else it })
                tuningPreset = null
            },
        )
    }
    if (creatingPreset || editorPreset != null) {
        LibraryPresetEditor(
            preset = editorPreset,
            nextSlot = (0..127).firstOrNull { slot -> libraryPresets.none { it.slot == slot } } ?: -1,
            onDismiss = { creatingPreset = false; editorPreset = null },
            onSave = { updated ->
                val next = if (libraryPresets.any { it.slot == updated.slot }) {
                    libraryPresets.map { if (it.slot == updated.slot) updated else it }
                } else libraryPresets + updated
                onLibraryChanged(next.sortedBy { it.slot })
                creatingPreset = false
                editorPreset = null
            },
            onDelete = { preset ->
                onLibraryChanged(libraryPresets.filterNot { it.slot == preset.slot })
                creatingPreset = false
                editorPreset = null
            },
        )
    }
}

@Composable
private fun SolarLeadTuningDialog(preset: LibraryPreset, onDismiss: () -> Unit, onSave: (LibraryPreset) -> Unit) {
    val initial = remember(preset) { preset.controls.associate { it.controller to it.value } }
    var cutoff by remember(preset) { mutableStateOf(initial.getValue(6).toFloat()) }
    var resonance by remember(preset) { mutableStateOf(initial.getValue(13).toFloat()) }
    var fxA by remember(preset) { mutableStateOf(initial.getValue(93).toFloat()) }
    var fxB by remember(preset) { mutableStateOf(initial.getValue(91).toFloat()) }
    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("Tune ${preset.name}") },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(2.dp)) {
                Text("Solar Lead · save, then select the sound again to hear it. FX labels follow the manual's MIDI table; verify on your PC1X.", style = MaterialTheme.typography.bodySmall)
                listOf(
                    Triple("Brightness · filter", cutoff, { value: Float -> cutoff = value }),
                    Triple("Filter resonance", resonance, { value: Float -> resonance = value }),
                    Triple("Effect A mix", fxA, { value: Float -> fxA = value }),
                    Triple("Effect B mix", fxB, { value: Float -> fxB = value }),
                ).forEach { (label, value, change) ->
                    Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        Text(label, modifier = Modifier.width(145.dp), style = MaterialTheme.typography.bodySmall)
                        Slider(value = value, onValueChange = change, valueRange = 0f..127f, modifier = Modifier.weight(1f))
                        Text(value.toInt().toString(), modifier = Modifier.width(32.dp), style = MaterialTheme.typography.bodySmall)
                    }
                }
            }
        },
        confirmButton = { TextButton(onClick = { onSave(SolarLeadTuning.update(preset, mapOf(6 to cutoff.toInt(), 13 to resonance.toInt(), 93 to fxA.toInt(), 91 to fxB.toInt()))) }) { Text("SAVE") } },
        dismissButton = { TextButton(onClick = onDismiss) { Text("CANCEL") } },
    )
}

@Composable
private fun LibraryPresetEditor(
    preset: LibraryPreset?,
    nextSlot: Int,
    onDismiss: () -> Unit,
    onSave: (LibraryPreset) -> Unit,
    onDelete: (LibraryPreset) -> Unit,
) {
    var name by remember(preset) { mutableStateOf(preset?.name.orEmpty()) }
    var description by remember(preset) { mutableStateOf(preset?.description.orEmpty()) }
    var bank by remember(preset) { mutableStateOf(preset?.bankLsb ?: 0) }
    var program by remember(preset) { mutableStateOf(preset?.program?.toString() ?: "0") }
    var controls by remember(preset) {
        mutableStateOf(preset?.controls?.joinToString(", ") { "${it.controller}:${it.value}" }.orEmpty())
    }
    var bankMenu by remember { mutableStateOf(false) }
    var error by remember(preset) { mutableStateOf<String?>(null) }

    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text(if (preset == null) "Add Library Sound" else "Edit Library Sound") },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                OutlinedTextField(name, { name = it }, label = { Text("Sound name") }, singleLine = true)
                OutlinedTextField(description, { description = it }, label = { Text("Description") }, singleLine = true)
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically) {
                    Box {
                        OutlinedButton(onClick = { bankMenu = true }) { Text("${bankName(bank)} ▾") }
                        DropdownMenu(expanded = bankMenu, onDismissRequest = { bankMenu = false }) {
                            listOf(0, 2, 4, 6).forEach { value ->
                                DropdownMenuItem(text = { Text(bankName(value)) }, onClick = { bank = value; bankMenu = false })
                            }
                        }
                    }
                    OutlinedTextField(
                        value = program,
                        onValueChange = { program = it.filter(Char::isDigit).take(3) },
                        label = { Text("Program 0–127") },
                        singleLine = true,
                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
                        modifier = Modifier.weight(1f),
                    )
                }
                OutlinedTextField(
                    value = controls,
                    onValueChange = { controls = it },
                    label = { Text("Extra CC values") },
                    supportingText = { Text("Format: controller:value, e.g. 1:0, 91:70") },
                    singleLine = true,
                )
                error?.let { Text(it, color = MaterialTheme.colorScheme.error) }
            }
        },
        confirmButton = {
            TextButton(onClick = {
                val parsedProgram = program.toIntOrNull()
                val parsedControls = runCatching {
                    controls.split(',').map(String::trim).filter(String::isNotEmpty).map { item ->
                        val pair = item.split(':', limit = 2).map(String::trim)
                        require(pair.size == 2)
                        val cc = pair[0].toInt()
                        val value = pair[1].toInt()
                        require(cc in 0..127 && value in 0..127)
                        MidiControl(cc, value)
                    }
                }.getOrElse { error = "CC format must be controller:value, both 0–127"; return@TextButton }
                if (name.isBlank() || parsedProgram !in 0..127 || (preset == null && nextSlot < 0)) {
                    error = if (preset == null && nextSlot < 0) "My Library has no free slots" else "Enter a name and Program 0–127"
                } else {
                    onSave(LibraryPreset(
                        slot = preset?.slot ?: nextSlot,
                        name = name.trim(),
                        description = description.trim(),
                        bankMsb = preset?.bankMsb ?: 0,
                        bankLsb = bank,
                        program = parsedProgram!!,
                        controls = parsedControls,
                    ))
                }
            }) { Text("SAVE") }
        },
        dismissButton = {
            Row {
                if (preset != null) TextButton(onClick = { onDelete(preset) }) { Text("DELETE") }
                TextButton(onClick = onDismiss) { Text("CANCEL") }
            }
        },
    )
}

@Composable
private fun ConnectionCard(
    status: ConnectionStatus,
    devices: List<MidiDeviceSummary>,
    selectedDeviceId: Int?,
    receivePorts: List<MidiPort>,
    transmitPorts: List<MidiPort>,
    selectedReceivePort: Int?,
    selectedTransmitPort: Int?,
    error: String?,
    onDeviceSelected: (Int) -> Unit,
    onReceivePortSelected: (Int) -> Unit,
    onTransmitPortSelected: (Int) -> Unit,
) {
    Card(
        Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(16.dp),
        colors = androidx.compose.material3.CardDefaults.cardColors(containerColor = Color(0xFF151D27)),
    ) {
        Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                StatusDot(status)
                Text(
                    when (status) {
                        ConnectionStatus.NO_DEVICE -> "No MIDI device"
                        ConnectionStatus.OPENING -> "Opening MIDI device…"
                        ConnectionStatus.CONNECTED -> "MIDI connected"
                        ConnectionStatus.ERROR -> "MIDI error"
                    },
                    fontWeight = FontWeight.SemiBold,
                )
            }
            SelectionMenu(
                label = "Device",
                options = devices,
                selected = devices.firstOrNull { it.id == selectedDeviceId },
                optionText = { it.name },
                onSelected = { onDeviceSelected(it.id) },
            )
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Box(Modifier.weight(1f)) {
                    SelectionMenu(
                        label = "MIDI IN (receive)",
                        options = receivePorts,
                        selected = receivePorts.firstOrNull { it.number == selectedReceivePort },
                        optionText = { "${it.number}: ${it.name}" },
                        onSelected = { onReceivePortSelected(it.number) },
                    )
                }
                Box(Modifier.weight(1f)) {
                    SelectionMenu(
                        label = "MIDI OUT (send)",
                        options = transmitPorts,
                        selected = transmitPorts.firstOrNull { it.number == selectedTransmitPort },
                        optionText = { "${it.number}: ${it.name}" },
                        onSelected = { onTransmitPortSelected(it.number) },
                    )
                }
            }
            Text(
                "Available ports: ${receivePorts.size} receive, ${transmitPorts.size} send",
                style = MaterialTheme.typography.bodySmall,
            )
            if (error != null) Text(error, color = MaterialTheme.colorScheme.error, style = MaterialTheme.typography.bodySmall)
        }
    }
}

@Composable
private fun AdvancedControlsCard(
    programText: String,
    enabled: Boolean,
    onProgramChanged: (String) -> Unit,
    onSend: () -> Unit,
    connectionContent: @Composable () -> Unit,
) {
    Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Card(
            Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(16.dp),
            colors = androidx.compose.material3.CardDefaults.cardColors(containerColor = Color(0xFF151D27)),
        ) {
            Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text("MANUAL PROGRAM", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.primary)
                UsageGuide("Choose MIDI IN to receive notes from the PC1X and MIDI OUT to send notes back. Play a key to check IN; send a Program Change to check OUT.")
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically) {
                    OutlinedTextField(value = programText, onValueChange = { value -> if (value.isEmpty() || (value.all(Char::isDigit) && (value.toIntOrNull() ?: 0) <= 127)) onProgramChanged(value) }, modifier = Modifier.weight(1f), label = { Text("0–127") }, singleLine = true, keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number))
                    Button(onClick = onSend, enabled = enabled, modifier = Modifier.height(56.dp)) { Text("SEND") }
                }
            }
        }
        connectionContent()
    }
}

@Composable
private fun ArpeggiatorCard(
    enabled: Boolean,
    feedback: String?,
    bpmText: String,
    division: ArpDivision,
    pattern: ArpPattern,
    octaves: Int,
    gateText: String,
    latch: Boolean,
    preset: ArpPreset,
    running: Boolean,
    onBpmChanged: (String) -> Unit,
    onDivisionChanged: (ArpDivision) -> Unit,
    onPatternChanged: (ArpPattern) -> Unit,
    onOctavesChanged: (Int) -> Unit,
    onGateChanged: (String) -> Unit,
    onLatchChanged: (Boolean) -> Unit,
    onPresetSelected: (ArpPreset) -> Unit,
    onStart: () -> Unit,
    onStop: () -> Unit,
) {
    Card(
        Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(18.dp),
        colors = androidx.compose.material3.CardDefaults.cardColors(containerColor = Color(0xFF151D27)),
    ) {
        Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
                Column {
                    Text("ARPEGGIATOR", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.primary)
                    Text("Notes from MIDI IN → MIDI OUT", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
                Text(if (running) "● RUNNING" else "STOPPED", color = if (running) Color(0xFF62D68A) else MaterialTheme.colorScheme.onSurfaceVariant, fontWeight = FontWeight.Bold)
            }
            UsageGuide("Stop active Zones first, unless using the ARP LEFT zone layout. Set style and tempo, tap START ARP, then hold PC1X keys. Stop the arp before editing its settings. LATCH keeps the last chord after release and a new chord replaces it. Local Control Off prevents doubled notes.")
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically) {
                ArpMenu("STYLE", preset.name, ArpPresets.museStyles, { it.name }, onPresetSelected, Modifier.weight(2f), enabled = !running)
                OutlinedTextField(value = bpmText, onValueChange = { value -> if (value.isEmpty() || value.all(Char::isDigit)) onBpmChanged(value) }, modifier = Modifier.weight(1f), label = { Text("BPM") }, singleLine = true, enabled = !running, keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number))
            }
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically) {
                OutlinedTextField(value = gateText, onValueChange = { value -> if (value.isEmpty() || value.all(Char::isDigit)) onGateChanged(value) }, modifier = Modifier.weight(1f), label = { Text("GATE %") }, singleLine = true, enabled = !running, keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number))
                ArpMenu("DIVISION", division.label, ArpDivision.values().toList(), { it.label }, onDivisionChanged, Modifier.weight(1f), enabled = !running)
                ArpMenu("DIRECTION", pattern.name.replace('_', '-'), ArpPattern.values().toList(), { it.name.replace('_', '-') }, onPatternChanged, Modifier.weight(1f), enabled = !running)
            }
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                ArpMenu("OCTAVES", octaves.toString(), (1..3).toList(), { it.toString() }, onOctavesChanged, Modifier.weight(1f), enabled = !running)
                OutlinedButton(onClick = { onLatchChanged(!latch) }, enabled = !running, modifier = Modifier.weight(1f).height(56.dp), colors = ButtonDefaults.outlinedButtonColors(contentColor = if (latch) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurface)) { Text(if (latch) "LATCH ON" else "LATCH OFF") }
                Spacer(Modifier.weight(1f))
            }
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Button(onClick = onStart, enabled = enabled && !running, modifier = Modifier.weight(1f).height(54.dp)) { Text("START ARP") }
                OutlinedButton(onClick = onStop, enabled = running, modifier = Modifier.weight(1f).height(54.dp)) { Text("STOP ARP") }
            }
            if (!enabled) Text("MIDI IN and MIDI OUT must both show OK.", color = Color(0xFFFFD28A), style = MaterialTheme.typography.bodySmall)
            feedback?.let {
                Text(
                    it,
                    color = if (it.contains("running", ignoreCase = true)) Color(0xFF62D68A) else Color(0xFFFFD28A),
                    style = MaterialTheme.typography.bodySmall,
                    fontWeight = FontWeight.SemiBold,
                )
            }
            Text(if (latch) "Latch keeps the pattern running after releasing the keys. Press STOP ARP to clear it." else "Hold keys on the PC1X to build the pattern. Release all keys to stop sounding notes.", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
    }
}

@Composable
private fun <T> ArpMenu(label: String, selectedText: String, options: List<T>, optionText: (T) -> String, onSelected: (T) -> Unit, modifier: Modifier = Modifier, enabled: Boolean = true) {
    var expanded by remember { mutableStateOf(false) }
    Box(modifier) {
        OutlinedButton(onClick = { expanded = true }, enabled = enabled, modifier = Modifier.fillMaxWidth().height(56.dp)) {
            Column(horizontalAlignment = Alignment.CenterHorizontally) { Text(label, style = MaterialTheme.typography.labelSmall); Text(selectedText, maxLines = 1) }
        }
        DropdownMenu(expanded = expanded, onDismissRequest = { expanded = false }) {
            options.forEach { option -> DropdownMenuItem(text = { Text(optionText(option)) }, onClick = { expanded = false; onSelected(option) }) }
        }
    }
}

@Composable
private fun ProgramChangeCard(
    programText: String,
    currentProgram: Int,
    channel: Int,
    enabled: Boolean,
    feedback: String?,
    onProgramChanged: (String) -> Unit,
    onChannelChanged: (Int) -> Unit,
    onQuickProgram: (Int) -> Unit,
    onSend: () -> Unit,
) {
    Card(Modifier.fillMaxWidth()) {
        Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
                Column {
                    Text("PROGRAM", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.primary)
                    Text(currentProgram.toString().padStart(3, '0'), style = MaterialTheme.typography.displaySmall, fontWeight = FontWeight.Bold)
                }
                ChannelMenu(channel, onChannelChanged)
            }
            Text("QUICK RECALL", style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
            Column(verticalArrangement = Arrangement.spacedBy(7.dp)) {
                (0..3).forEach { row ->
                    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(7.dp)) {
                        (0..3).forEach { column ->
                            val program = row * 4 + column
                            FilledTonalButton(
                                onClick = { onQuickProgram(program) },
                                enabled = enabled,
                                modifier = Modifier.weight(1f).height(52.dp),
                            ) { Text(program.toString().padStart(3, '0'), fontWeight = FontWeight.Bold) }
                        }
                    }
                }
            }
            HorizontalDivider()
            Text("MANUAL PROGRAM", style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(8.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                OutlinedTextField(
                    value = programText,
                    onValueChange = onProgramChanged,
                    modifier = Modifier.weight(1f),
                    label = { Text("Program (0–127)") },
                    singleLine = true,
                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
                )
                OutlinedButton(onClick = { if (programText.toIntOrNull() in 0..127) onQuickProgram(programText.toInt()) }, enabled = enabled, modifier = Modifier.height(56.dp)) {
                    Text("RECALL")
                }
            }
            Button(onClick = onSend, enabled = enabled, modifier = Modifier.fillMaxWidth()) {
                Text("SEND PROGRAM CHANGE")
            }
            if (feedback != null) Text(feedback, style = MaterialTheme.typography.bodySmall)
        }
    }
}

@Composable
private fun ChannelMenu(channel: Int, onSelected: (Int) -> Unit, compact: Boolean = false, enabled: Boolean = true) {
    var expanded by remember { mutableStateOf(false) }
    Box {
        OutlinedButton(onClick = { expanded = true }, enabled = enabled, modifier = Modifier.height(if (compact) 40.dp else 56.dp)) {
            Text("Channel $channel")
        }
        DropdownMenu(expanded = expanded, onDismissRequest = { expanded = false }) {
            (1..16).forEach { value ->
                DropdownMenuItem(
                    text = { Text("Channel $value") },
                    onClick = { expanded = false; onSelected(value) },
                )
            }
        }
    }
}

@Composable
private fun <T> SelectionMenu(
    label: String,
    options: List<T>,
    selected: T?,
    optionText: (T) -> String,
    onSelected: (T) -> Unit,
) {
    var expanded by remember { mutableStateOf(false) }
    Column {
        Text(label, style = MaterialTheme.typography.labelSmall)
        Box(Modifier.fillMaxWidth()) {
            OutlinedButton(
                onClick = { expanded = true },
                enabled = options.isNotEmpty(),
                modifier = Modifier.fillMaxWidth(),
            ) {
                Text(selected?.let(optionText) ?: "None", maxLines = 1)
            }
            DropdownMenu(expanded = expanded, onDismissRequest = { expanded = false }) {
                options.forEach { option ->
                    DropdownMenuItem(
                        text = { Text(optionText(option)) },
                        onClick = { expanded = false; onSelected(option) },
                    )
                }
            }
        }
    }
}

@Composable
private fun StatusDot(status: ConnectionStatus) {
    val color = when (status) {
        ConnectionStatus.CONNECTED -> Color(0xFF138A3D)
        ConnectionStatus.OPENING -> Color(0xFFE59A00)
        ConnectionStatus.ERROR -> Color(0xFFC62828)
        ConnectionStatus.NO_DEVICE -> Color.Gray
    }
    Box(Modifier.background(color, RoundedCornerShape(50)).padding(5.dp))
}

@Composable
private fun LogEntry(entry: MidiLogEntry) {
    val time = remember(entry.timestampMillis) {
        SimpleDateFormat("HH:mm:ss.SSS", Locale.getDefault()).format(Date(entry.timestampMillis))
    }
    Card(Modifier.fillMaxWidth()) {
        Column(Modifier.padding(10.dp), verticalArrangement = Arrangement.spacedBy(3.dp)) {
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                Text(
                    if (entry.direction == MidiLogEntry.Direction.RX) "MIDI IN" else "MIDI OUT",
                    fontWeight = FontWeight.Bold,
                    color = if (entry.direction == MidiLogEntry.Direction.RX) Color(0xFF1565C0) else Color(0xFF6A1B9A),
                )
                Text(time, style = MaterialTheme.typography.labelSmall)
            }
            Text(entry.rawHex, fontFamily = FontFamily.Monospace, fontWeight = FontWeight.Bold)
            HorizontalDivider()
            Text(entry.title, fontWeight = FontWeight.SemiBold)
            entry.details.forEach { Text(it, style = MaterialTheme.typography.bodySmall) }
        }
    }
}
