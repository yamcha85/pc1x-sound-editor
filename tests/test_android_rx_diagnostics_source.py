"""Static safety guards; not a runtime Android or hardware test."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1] / "android/app/src/main/java/it/giuseppe/pc1xcontrol"

class DiagnosticSourceGuards(unittest.TestCase):
    def test_rendering_and_projection_have_no_transport_operations(self):
        for name in ("ui/RxDiagnosticsPanel.kt", "midi/RxDiagnosticView.kt", "midi/RxDiagnosticsCounter.kt"):
            text = (ROOT / name).read_text(encoding="utf-8")
            for forbidden in ("openDevice(", "openInputPort(", "openOutputPort(", "requestPermission(", "send(", "sendResearchSysEx(", "DirectUsbMidi("):
                self.assertNotIn(forbidden, text, name)

    def test_rx_callback_uses_generation_and_no_payload_logcat(self):
        manager = (ROOT / "midi/AndroidMidiManager.kt").read_text(encoding="utf-8")
        direct = (ROOT / "midi/DirectUsbMidi.kt").read_text(encoding="utf-8")
        self.assertIn("generation != openGeneration.get()", manager)
        self.assertIn("receiverFor(generation)", manager)
        self.assertIn("acceptReceived(bytes, 0, bytes.size, generation)", manager)
        self.assertNotIn('Log.i(TAG, "RX RAW:', manager)
        self.assertNotIn('Log.d(AndroidMidiManager.TAG, "USB RX PACKETS:', direct)

if __name__ == "__main__": unittest.main()
