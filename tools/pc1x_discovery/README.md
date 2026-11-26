# Offline differential discovery

Run from the repository root with Python 3.11 or later:

```sh
python -m tools.pc1x_discovery path/to/experiment.json path/to/discovery-report.json
```

Paths in the manifest are local and are resolved relative to the manifest. Choose a new output file for each run. The command refuses all existing destinations, including aliases of a capture. The output excludes local paths and all original byte values, regardless of the claimed source. It includes metadata, hashes, XOR masks, change positions and cautious hypotheses. Do not publish a manifest containing private paths or raw dumps.

Each experiment has an ID, a source (SYNTHETIC, PC2_GUI, PC1X_READBACK, PC1X_AUDIO), an action, a layout and a list of confounders. The source and action are claims supplied by the researcher; SYNTHETIC is not authenticated and never enables raw output. They are not established by the tool. Use decoded_body for a locally decoded body or pc1x_observed_form1 for the previously observed single Program SysEx envelope. Input SHA-256 and lengths must match. Supported PC1X framed inputs are checksum and padding checked. A decoded body has no framing or checksum; its provenance and layout require independent evidence.

Use layout UNKNOWN when the 290-byte common prefix and 232-byte stride have not been demonstrated for the sample. Only a declared pc1x_observed_290_232 layout with a recognized length produces candidate relative offsets. Program name is checked against a framed input when supplied. OS, slot, algorithm, context identity and GUI action remain external claims.

The JSON report schema is schemas/pc1x-discovery-report.schema.json. The tool does not validate an audio recording, authorize a write, create MIDI, update the atlas or change the allowlist. A single-bit XOR or a contiguous multi-byte range is a hypothesis, not proof of a parameter or endianness.

Run the synthetic example generator and analyze its output:

```sh
python -m tools.pc1x_discovery.synthetic_example /tmp/pc1x-discovery
python -m tools.pc1x_discovery /tmp/pc1x-discovery/experiment.json /tmp/pc1x-discovery/report.json
```

For private historical captures construct the same manifest locally, preserve exact provenance and hashes, and keep the inputs outside Git. Compare the report with the existing capture logs, including restore and induced changes. A matching frame hash does not establish the OS, instrument or audible semantics.

Hypotheses are grouped by source, action, layout, decoded body size, both before/after contexts and offset. Unknown or changed context, declared confounders and cross-layer changes are classified as uncertain and excluded from support and counterexamples. Layer bounds are enforced for the declared observed layout. PC2 GUI input requires layout UNKNOWN. Otherwise comparable pairs of decoded PC2 GUI bodies can support a body-relative offset. Layer-relative coordinates and PC1X atlas candidates remain unset. An unknown layout remains a confounder for other inputs.

The report suggests up to two offline comparisons based on the available evidence. Conflicting results, missing eligible pairs and unreplicated changes lead to different proposals. Each proposal tells the researcher what outcome would discriminate and starts from retained captures with checked baselines.

Synthetic value-pair and multibyte-value fields are intentionally empty because the engine cannot authenticate synthetic provenance. Review metadata and XOR masks before publication.
