# Android integrated review branch and regression findings

The PC1X Next branch `codex/pc1x-android-integrated-review` combines 036 → 037 → 038 in order on main base `365522b`, plus tablet QA work. Review [the branch report](https://github.com/yamcha85/kurzweil-pc1x-research/blob/codex/pc1x-android-integrated-review/coordination/results/android-integration-review/REPORT.md) before any merge or acceptance.

Build, JVM tests and catalog generation pass. Full Python suite has two failures independently reproduced on the unchanged base: Windows Python 3.12 accepts 2000 nested arrays and the Python patch validator returns `status=invalid` and `can_apply=false` with exit 0 rather than the test's required exit 2; coordinator queue test requires task_file under coordinator-tasks while seven coordinator-owned entries point to review/results files. Coordinator queue not edited. The Android parser separately rejects nesting beyond 32.

Previously obtained real tablet QA is retained. Fresh integrated QA was interrupted by tablet ADB disconnect; no new device success is claimed. The original PC1X allowlist stays empty, and 036/037/038 stay submitted pending review.
