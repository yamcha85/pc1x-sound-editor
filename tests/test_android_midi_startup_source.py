"""Static regression checks for Android's passive MIDI cold-start path.

These tests inspect production source; they do NOT exercise Android USB APIs.
They complement, never replace, Gradle JVM tests and instrumented tests.
"""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
JAVA = ROOT / "android/app/src/main/java/it/giuseppe/pc1xcontrol"


def source(relative):
    return (JAVA / relative).read_text(encoding="utf-8")


def body(text, signature):
    """Return a balanced-brace Kotlin method body, ignoring no exotic syntax."""
    start = text.index(signature)
    brace = text.index("{", start)
    depth = 0
    for i in range(brace, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return text[brace + 1:i]
    raise AssertionError("Unclosed function: " + signature)


class AndroidMidiColdStartSourceTests(unittest.TestCase):
    def test_activity_lifecycle_calls_controller_not_midi_manager(self):
        text = source("MainActivity.kt")
        self.assertIn("controller.start()", body(text, "override fun onStart()"))
        self.assertNotIn("midi.start(", body(text, "override fun onStart()"))

    def test_controller_start_is_gate_only(self):
        text = source("pc1x/Pc1xController.kt")
        self.assertRegex(text, r"fun start\(\)\s*=\s*midiStartupGate\.onForeground\(\)")
        self.assertRegex(text, r"fun requestReceiveOnlyMidi\(\)\s*=\s*midiStartupGate\.requestReceiveOnly\(\)")
        self.assertIn("midi.start(receiveOnly = true)", text)

    def test_gate_foreground_does_not_connect(self):
        text = source("pc1x/MidiStartupGate.kt")
        foreground = body(text, "fun onForeground()")
        self.assertNotIn("transport.", foreground)
        self.assertIn("transport.connectReceiveOnly()", body(text, "fun requestReceiveOnly()"))

    def test_receive_only_blocks_transmit_and_send(self):
        text = source("midi/AndroidMidiManager.kt")
        self.assertIn("@Volatile private var receiveOnly = true", text)
        self.assertIn("if (receiveOnly) return", body(text, "private fun openTransmitPort("))
        self.assertIn("if (directUsb != null || receiveOnly) return", body(text, "fun selectTransmitPort("))
        self.assertIn("if (receiveOnly || !_state.value.transmitReady)", body(text, "fun send("))
        self.assertIn("if (!receiveOnly && transmitNumber != null)", text)
        self.assertIn("if (receiveOnly || !snapshot.transmitReady", body(text, "fun sendResearchSysEx("))

    def test_stale_receive_open_rejected_before_android_api_call(self):
        text = source("midi/AndroidMidiManager.kt")
        receive = body(text, "private fun openReceivePort(")
        guard = "if (!started || generation != openGeneration.get()) return"
        self.assertIn(guard, receive)
        self.assertLess(receive.index(guard), receive.index("device.openOutputPort("))

    def test_direct_usb_open_does_not_send_packets(self):
        text = source("midi/DirectUsbMidi.kt")
        # Endpoint discovery and claiming is not the same as transmitting bytes.
        # Keep bulk OUT writes confined to the explicit send() method.
        open_body = body(text, "private fun openPermitted(")
        read_body = body(text, "private fun readLoop(")
        send_body = body(text, "fun send(message: ByteArray, cable: Int)")
        self.assertNotIn("bulkTransfer(", open_body)
        self.assertNotIn("UsbMidiPackets.encode(", open_body)
        self.assertNotIn("UsbMidiPackets.encode(", read_body)
        self.assertIn("UsbMidiPackets.encode(message, cable)", send_body)
        self.assertIn("usb.bulkTransfer(endpoint, packet, packet.size", send_body)

    def test_no_start_from_composable_opt_in_panel(self):
        text = source("ui/MidiReceiveOnlyOptInPanel.kt")
        self.assertNotIn("AndroidMidiManager", text)
        self.assertNotIn("openDevice(", text)
        self.assertNotIn("send(", text)


if __name__ == "__main__":
    unittest.main()
