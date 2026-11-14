package it.giuseppe.pc1xcontrol.pc1x

data class MidiControl(
    val controller: Int,
    val value: Int,
)

data class LibraryPreset(
    val slot: Int,
    val name: String,
    val description: String,
    val bankMsb: Int,
    val bankLsb: Int,
    val program: Int,
    val controls: List<MidiControl>,
)

/** Named starting points based on the factory PC1X banks documented in the manual. */
object PresetBank {
    /** App-side performance presets. They do not overwrite programs stored in the PC1X. */
    val personal = listOf(
        LibraryPreset(
            slot = 0,
            name = "Rudess Lead",
            description = "Solar Lead · layered resonant prog solo",
            bankMsb = 0,
            bankLsb = 0,
            program = 80,
            controls = listOf(
                MidiControl(1, 0),    // Keep vibrato under the player's Mod Wheel/aftertouch.
                MidiControl(29, 127), // Solar Lead SW4 layer switch; exact audible effect to verify.
                MidiControl(6, 102),  // PC1X Knob C: bright, but not fully open, low-pass filter.
                MidiControl(13, 76),  // PC1X Knob D: focused resonance without excessive whistle.
                MidiControl(11, 127), // Expression.
                MidiControl(91, 70),  // MIDI wet/dry: FX-B per PC1X manual p. 3-12.
                MidiControl(93, 26),  // MIDI wet/dry: FX-A per PC1X manual p. 3-12.
            ),
        ),
        LibraryPreset(
            slot = 1,
            name = "Sherinian Monster",
            description = "Elan Lead · focused nasal lead with aggressive layer sweep",
            bankMsb = 0,
            bankLsb = 6,
            program = 83,
            controls = listOf(
                MidiControl(1, 0),
                MidiControl(29, 127), // SW4: alternate layer balance from the factory program.
                MidiControl(6, 94),   // Knob C: bright but controlled filter cutoff.
                MidiControl(13, 100), // Knob D: pronounced nasal resonance.
                MidiControl(11, 127),
                MidiControl(91, 82),
                MidiControl(93, 10),
            ),
        ),
        LibraryPreset(
            slot = 2,
            name = "Sherinian A · Tubes",
            description = "Trashed Tubes · distorted, feedback-ready guitar lead",
            bankMsb = 0,
            bankLsb = 6,
            program = 103,
            controls = listOf(
                MidiControl(1, 0),
                MidiControl(6, 112),
                MidiControl(13, 91),
                MidiControl(11, 127),
                MidiControl(91, 84),
                MidiControl(93, 10),
            ),
        ),
        LibraryPreset(
            slot = 3,
            name = "Sherinian B · Anti Rez",
            description = "Anti Rez · four detuned layers and resonant sweep",
            bankMsb = 0,
            bankLsb = 6,
            program = 90,
            controls = listOf(
                MidiControl(1, 0),
                MidiControl(29, 127),
                MidiControl(6, 88),
                MidiControl(13, 105),
                MidiControl(11, 127),
                MidiControl(91, 76),
                MidiControl(93, 8),
            ),
        ),
    )
}
