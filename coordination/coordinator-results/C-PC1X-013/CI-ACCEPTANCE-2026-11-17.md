# C-PC1X-013 — CI acceptance evidence (2026-11-17)

Mission v3, coordinator-only. Reviewed both queues and recent commits. The complete viewer/research unittest workflow **44116722411**, HEAD `5dd6b229e2953b52b94c0069639b7c436d01dbc6`, concluded **success** (job `unittest`, step `Run complete research and viewer test suite`). This is the run relevant to the 56-card Draft 2020-12 mutation gate, not the later coordination-only run. The newer HEAD `0453212abde1b20bbe47ea18c34b7f0969ac0503` has successful coordination workflow 44128306093 and handoff workflow 44128306072; neither should be misrepresented as a rerun of the complete Python suite.

Evidence: https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/44116722411 and https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/44128306093

Acceptance limited to the coordinator's **read-only DTO/schema, 56-candidate projection, negative validation and documented Android handoff**. C-PC1X-013 can close as an offline contract deliverable; PC1X-036/037/038 remain Codex pending, not performed by coordinator. No device verification, OS compatibility inference, serializer authorization, Android instrumented test or MIDI. Generic write allowlist remains 0/56. The UI must not convert any candidate into an editable control. No hardware consent requested or implied.
