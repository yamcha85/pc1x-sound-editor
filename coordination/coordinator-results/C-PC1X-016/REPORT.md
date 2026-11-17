# C-PC1X-016 — Navigation invariant guard

Added `test_navigation_invariants.py` (six stdlib unittest cases): baseline count/unique IDs, negative count mismatch, duplicate ID, missing fallback, writable fallback, and incorrectly unsupported family.

**Read-time audit (GitHub connector):** atlas contains 56 fields with 56 distinct IDs; navigation manifest declares 56 candidates, 0 editable, unclassified read-only fallback and not_catalogued for absent families.

**Execution status:** source and fixtures inspected, but Python unittest and GitHub Actions execution have **not** been observed in this run. Run from repository root:

```sh
python -m unittest discover -s coordination/coordinator-results/C-PC1X-016 -p 'test_*.py' -v
```

This is a contract-level test, not an Android navigation integration test. It does not prove all 56 cards render, that a parameter is writable, or that OS1.01 and OS2.02 are interchangeable. No MIDI, hardware, audio, proprietary binary or device action.
