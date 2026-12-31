# PC1X Sound Editor

An open-source project to build a parameter editor for the **Kurzweil PC1X** on Android tablets. The PC1X remains the sound engine: the app aims to help musicians understand, inspect and eventually edit its sound parameters safely.

Contributions are welcome from Android developers, musicians, PC1X owners, and people experienced in MIDI, synthesizer architectures, documentation or reverse engineering. You do not need to own a PC1X to help with the app, tests or documentation.

## Project status

This is an **in-progress research and development project**, not a complete sound editor. The Android app and research tools are in the repository, but many sound parameters still need their meaning, valid ranges and editing behavior verified for the PC1X and the relevant OS version.

The current layer atlas lists 56 candidate fields; none is enabled for generic layer writing in the [edit allowlist](evidence/pc1x-edit-allowlist-matrix-v0.14.json). Some effect-related experiments have a separate, limited scope. A simulated result or a finding on a PC2 does not by itself prove behavior on a PC1X. Unsupported or unverified fields must remain read-only.

The goal is an editor that can navigate Program layers, keymaps, DSP, filters, envelopes, modulation, effects and controllers, as far as the instrument actually permits. A structured JSON format should let external tools describe and validate sounds; an AI service is not required inside the app. See the [project mission](docs/SOUND-DESIGN-MISSION.md) and [roadmap](docs/roadmap.md) for details (currently in Italian).

## How to help

- **Android:** improve parameter navigation, read-only inspection, accessibility and tests in the Kotlin/Jetpack Compose app.
- **Sound engine research:** help establish parameter semantics, ranges, dependencies and PC1X OS compatibility using reproducible, well-scoped evidence.
- **Offline editing:** improve validation, safe change planning, diffs and rollback for fields whose editing has been demonstrated.
- **Documentation and review:** translate or clarify documentation, review evidence, reproduce tests and report confusing behavior.

Open a GitHub issue to discuss an idea or a finding, or submit a pull request with a focused change. Before substantial work, check existing issues, pull requests, the [workboard](coordination/WORKBOARD.md) and the [two task queues](coordination/DUAL-QUEUE-RULES.md) to avoid duplication. In a pull request, explain the problem, your change, how you tested it and any limitations. For research, identify the model and OS, inputs, assumptions, controls and reproducible evidence; distinguish hypotheses, simulations and actual hardware observations.

The project's existing coordination documents and much of its research are in Italian. English issues and pull requests are welcome. If a document is difficult to follow, please ask in an issue.

## Getting started

The canonical Android project is in [`android/`](android/). Install JDK 17 or newer and Android SDK 35, then run from that directory:

```sh
# macOS / Linux
./gradlew testDebugUnitTest assembleDebug
```

```powershell
# Windows PowerShell
.\gradlew.bat testDebugUnitTest assembleDebug
```

Configure the Android SDK in Android Studio or through your environment. The debug APK is written to `android/app/build/outputs/apk/debug/`. Building it does not verify behavior on a tablet or authorize installation. Some tests requiring private PC1X captures are skipped if those local fixtures are unavailable; synthetic tests can still run. See the [Android README](android/README.md) for details.

The repository also contains Python research and validation tools in [`tools/`](tools/) and tests in [`tests/`](tests/). Project maintainers use `python tools/run_task_checks.py` as the local delivery gate; full checks require Python dependencies `capstone` and `jsonschema`, as well as the Android toolchain. Missing private inputs and skipped checks should be reported explicitly.

For a step-by-step development and research handoff, including synthetic tests, local firmware inputs, and known reproduction gaps, see the [English contributor guide](docs/CONTRIBUTING-EN.md).

## Hardware and research safety

Preserve original data and backups. Do not send MIDI/SysEx, write Programs, install an APK, flash firmware or perform physical tests as part of this project without the owner's specific consent for the operation. Do not submit proprietary firmware, ROMs, raw SysEx dumps, private captures, commercial audio, credentials or other secrets to GitHub. Share permitted documentation, synthetic fixtures, hashes and appropriately scoped findings instead.

## Repository guide

Find research by task ID or topic with `python tools/search_evidence.py FUN 61`. See the [search examples](docs/CONTRIBUTING-EN.md#find-research-evidence) for report searches and parameter lookups.

- [`android/`](android/) — Android app and its development documentation.
- [`tools/`](tools/) and [`tests/`](tests/) — offline research, validation and tests.
- [`schemas/`](schemas/) and [`evidence/`](evidence/) — parameter models and evidence records.
- [`docs/roadmap.md`](docs/roadmap.md) — current milestones and limitations.
- [`coordination/`](coordination/) — task queues, results and reviews.
- [`AGENTS.md`](AGENTS.md) — project instructions for automated agents.

The [historical README](https://github.com/yamcha85/pc1x-sound-editor/blob/dac459d837d8cd17af22fffe2747ea59b094bd46/README.md) contains earlier research and references; its priorities may no longer be current.

## License

Project code and documentation are available under the [MIT License](LICENSE). Third-party firmware, instrument data and recordings are not included under that license.
