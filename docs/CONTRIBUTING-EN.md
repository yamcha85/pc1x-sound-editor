# Contributor quick start

Thank you for helping with PC1X Sound Editor. The [README](../README.md) describes the goal, current limitations and ways to contribute. This guide helps a new contributor build the project and understand which research can be reproduced without private material.

## Work that needs no instrument or firmware

Clone the repository, install Python 3.12, Git, JDK 17 or newer, and Android SDK 35. From the repository root, create a Python virtual environment and install the research dependencies:

```sh
python -m venv .venv
# macOS / Linux
. .venv/bin/activate
python -m pip install capstone==5.0.9 jsonschema==4.25.1
```

On Windows PowerShell, activate it with `.\.venv\Scripts\Activate.ps1` instead. For example, Python 3.12, Capstone 5.0.9 and jsonschema 4.25.1 were used for the focused synthetic tests below; other versions are not guaranteed to produce identical results.

Run these tests from the repository root:

```sh
python -m unittest tests.test_pc1x_object_provenance tests.test_pc1x_cpu32_audit -q
python -m tools.decode_pc1x_layer_firmware --help
```

The focused tests use synthetic inputs; the help command does not load a firmware image. The full Python suite is `python -m unittest discover -s tests -q`. Some tests depend on local private fixtures and may be skipped. Record skipped tests and their reasons instead of treating them as passed evidence.

Build the Android app from `android/` using `./gradlew testDebugUnitTest assembleDebug` on macOS/Linux or `.\gradlew.bat testDebugUnitTest assembleDebug` in PowerShell. The [Android README](../android/README.md) contains further details. The maintainer gate, `python tools/run_task_checks.py` from the root, runs the full checks, including Android with Gradle's `--offline` option; Gradle dependencies must already be cached. A successful build is not a hardware test.

## Firmware research: inputs and limits

Do not commit firmware, ROM images, raw SysEx, private captures, proprietary audio, credentials or other people's data. Keep inputs and generated research evidence outside the checkout. The project already contains decoders, synthetic fixtures, schemas, aggregate findings and reports that contributors can use without sharing proprietary material.

The existing OS 1.01 research used an official PC1X update package and a locally decoded image. Its provenance, image SHA-256, interpretation and limitations are documented in [PC1X-153](../coordination/results/PC1X-153/REPORT.md); the report links the manufacturer's historical download. Availability and rights to use a package must be checked by the contributor. **Do not install or transmit the update.** A firmware image from another model or OS version is not interchangeable evidence.

### Reconstruct the OS 1.01 research image locally

If you have the exact package identified by PC1X-153, the following uses existing repository functions to reconstruct the image without sending anything to an instrument. Save this snippet as `extract_pc1x101.py` **outside the repository**, then run it from the repository root with the local archive and a new output path, also outside the repository:

```sh
python -c "exec(open('/path/to/extract_pc1x101.py', encoding='utf-8').read())" /path/to/PC1X_COMB101.zip /path/to/new-firmware.bin
```

```python
import hashlib
import sys
import zipfile
from pathlib import Path

from tools.pc1x_discovery.preset_alignment import aligned_block, reconstruct_sysex

archive, output = map(Path, sys.argv[1:])
archive_hash = "e89d48300790400af88ff2936fa0dbd373e9330268f411f7be689eed866422d1"
image_hash = "be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630"
if hashlib.sha256(archive.read_bytes()).hexdigest() != archive_hash:
    raise ValueError("Unexpected archive SHA-256")
with zipfile.ZipFile(archive) as source:
    if source.testzip() is not None:
        raise ValueError("Archive integrity check failed")
    frames = [event["data"] for event in reconstruct_sysex(source.read("pc1xcomb101.mid"))]
if len(frames) != 29:
    raise ValueError("Unexpected number of messages")
image = b"".join(
    aligned_block(frame, index * 65536)[4:-4]
    for index, frame in enumerate(frames[1:-1], 1)
)
if len(image) != 1769472 or hashlib.sha256(image).hexdigest() != image_hash:
    raise ValueError("Decoded image does not match the research input")
with output.open("xb") as destination:
    destination.write(image)
print("Verified local research image written; keep it private.")
```

The snippet rejects a different archive or image and refuses to overwrite an existing output. It does not create the separate provenance JSON needed by the layer decoder. The reported hash identifies this research input; it does not prove which OS is installed on a particular instrument.

### Inspect factory Programs without personal captures

From the repository root, use the local image reconstructed above. Both commands check the OS 1.01 image hash and use the published Primary block widths. Program 81, layer 1 is an example.

```sh
python -m tools.decode_pc1x_layer_firmware 81 1 --image /path/to/new-firmware.bin --factory-only
python -m tools.decode_pc1x_lfo_firmware 81 1 --image /path/to/new-firmware.bin --factory-only --fun
```

The layer reader returned identical results for all 416 layers across 128 Primary Programs when compared with the PC1X-064 provenance route. Use the provenance route below for external Program files and the original audit.

### Run the full layer decoder with provenance

The layer decoder accepts explicit paths instead of relying on the original researcher's machine:

```sh
python -m tools.decode_pc1x_layer_firmware 81 1 --image /path/to/local/firmware.bin --provenance /path/to/local/object-provenance.json
```

Replace both paths with local files. This route expects the specific OS 1.01 image and a compatible provenance JSON; an update archive is not the decoded image. See `--help` and the [layer decoder source](../tools/decode_pc1x_layer_firmware.py). Its output is an offline interpretation, not a verified instrument state or permission to write a Program.

**Known reproduction gap:** the original provenance audit used the OS 2.02 update archive and two locally held, authorized Program captures, in addition to the tools in this repository. Those captures and the resulting detailed provenance JSON are not included. [PC1X-064](../coordination/results/PC1X-064/REPORT.md) documents the command and prerequisites. A contributor without equivalent lawful local inputs can run the synthetic tests and review the published aggregate evidence, but cannot fully reproduce that audit or the provenance-based example simply by cloning the repository. Do not substitute synthetic or PC2 data and present the result as equivalent PC1X evidence.

## Find research evidence

Run these commands from the repository root. The first two search task titles and evidence summaries in both queues. The third also searches tracked reports through Git. Terms are literal and case insensitive. Each result includes the task status and available report and manifest paths. The default limit is five.

```sh
python tools/search_evidence.py PC1X-242
python tools/search_evidence.py FUN 61
python tools/search_evidence.py routing FX --reports --limit 3
```

Open the report for the finding and its limits. Use the manifest to identify the tested revision and inputs. For a field by offset, OS or observed value, use `python tools/pc1x_evidence_index.py --help`. A completed task may document an unresolved question.

## Proposing a change

Discuss substantial work in an issue before starting, and check existing pull requests and the [workboard](../coordination/WORKBOARD.md). Submit focused pull requests with the problem, approach, checks run, skips and remaining limitations. For research, state the instrument model, OS version, provenance, assumptions, control cases and whether evidence is synthetic, simulated or observed on hardware. English contributions are welcome even though much historical documentation is in Italian.

Unverified fields remain read-only. Physical tests, MIDI/SysEx transmission, installing builds and writing to the instrument require the project owner's specific consent for each operation. Follow [AGENTS.md](../AGENTS.md) when working as an automated agent and the [mission](SOUND-DESIGN-MISSION.md) for product priorities.
