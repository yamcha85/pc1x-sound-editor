# C-PC1X-042 — GitHub Actions failure vs quota (2026-11-21)

## Verified evidence
- Workflow run [44890295783](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/44890295783), job 136804430407, **started and completed on a GitHub-hosted runner**. Checkout and Python setup succeeded.
- The Python test command executed and `test_coordinator_tasks_belong_here_and_files_exist` raised `KeyError: 'owner'`; job exit code 1. **This run was not blocked by exhausted Actions credits.**
- Main's later commit [3f48fd35](https://github.com/yamcha85/kurzweil-pc1x-research/commit/3f48fd35c24638b43ac9bf4506164bfa070cdf34) restored missing `owner` fields on C-PC1X-031/032. Independent JSON read of current main: 41/41 coordinator tasks and 39/39 Codex tasks have nonempty owner; no duplicate task IDs within either queue.
- Combined commit statuses for 3f48fd35 returned an empty list, **not evidence of CI success**. The connector's commit-workflow-runs endpoint only covers PR-triggered runs. No assertion about post-fix push CI or actual billing balance.

## Practical triage
1. If runner starts and logs show a Python/Gradle exception or nonzero exit: code/test failure, not exhausted credits.
2. If job never starts and GitHub explicitly reports quota/billing limits: check Actions usage and billing; a red status alone is insufficient.
3. Next verify the post-fix push workflow and test log; avoid speculative changes and expensive Android reruns merely to test quota.

No Android build, hardware, MIDI TX, SysEx or sound tests. PC1X write allowlist 0/56.
