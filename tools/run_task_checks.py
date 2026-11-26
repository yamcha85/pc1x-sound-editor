"""One-command local delivery gate; full logs stay outside the Git checkout."""
import argparse
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PYTHON = sys.executable
C = "coordination/coordinator-results"


def git(*args):
    return subprocess.check_output(
        ["git", "-C", str(ROOT), *args], stderr=subprocess.DEVNULL
    ).decode("utf-8", errors="replace").strip()


def android_needed(base):
    # Without a known task-start commit, be conservative.
    if not base:
        return True
    try:
        # Validate a task-start ancestor, not a moving branch name.
        if not re.fullmatch(r"[0-9a-fA-F]{40}", base):
            return True
        subprocess.check_call(
            ["git", "-C", str(ROOT), "merge-base", "--is-ancestor", base, "HEAD"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        paths = git("diff", "--name-only", "--no-renames", base, "--").splitlines()
        paths += git("ls-files", "--others", "--exclude-standard").splitlines()
        # Shared code, contracts, fixtures or build configuration may affect Android.
        # Only known documentation/coordination-only changes can skip the build.
        return any(not (p.endswith(".md") or p.startswith("coordination/tasks/")
                        or p.startswith("coordination/coordinator-tasks/")
                        or p in ("coordination/queue.json",
                                 "coordination/coordinator-queue.json",
                                 "coordination/hardware-queue.json"))
                   for p in paths)
    except (OSError, subprocess.SubprocessError):
        return True


def plan(build_android):
    def py(*args):
        return [PYTHON, *args]
    steps = [
        ("test-dependencies", py("-c", "import capstone, jsonschema"), ROOT),
        ("python-tests", py("-m", "unittest", "discover", "-s", "tests", "-q"), ROOT),
        ("compile", py("-m", "compileall", "-q", "viewer", "tools", "tests"), ROOT),
        ("catalog", py("tools/generate_android_parameter_catalog.py", "--check"), ROOT),
        ("promotion", py("tools/check_pc1x_promotion_matrix.py"), ROOT),
        ("catalog-contract", py(f"{C}/C-PC1X-061/test_catalog_contract.py"), ROOT),
        ("coverage", py(f"{C}/C-PC1X-059/validate_coverage.py",
                        f"{C}/C-PC1X-059/coverage-matrix.json", "--self-test",
                        "android/app/src/main/assets/parameter_catalog.json"), ROOT),
        ("dependencies", py(f"{C}/C-PC1X-060/validate_semantic_dependencies.py",
                            f"{C}/C-PC1X-060/semantic-dependencies.synthetic.json"), ROOT),
        ("dependency-tests", py(f"{C}/C-PC1X-060/test_semantic_dependencies.py"), ROOT),
        ("rx-synthetic", py("tools/validate_android_pc1x_rx_evidence.py",
                            "tests/fixtures/android-pc1x-rx-synthetic.json"), ROOT),
        ("rx-events", py("tools/validate_android_pc1x_rx_evidence.py",
                         "tests/fixtures/android-pc1x-rx-synthetic-events.json"), ROOT),
    ]
    if build_android:
        wrapper = ["gradlew.bat"] if os.name == "nt" else ["bash", "./gradlew"]
        if os.name == "nt":
            wrapper = [str(ROOT / "android" / "gradlew.bat")]
        steps.append(("android", wrapper + [
            ":app:testDebugUnitTest", ":app:assembleDebug",
            ":app:assembleDebugAndroidTest", "--offline", "--no-daemon", "--console=plain",
        ], ROOT / "android"))
    return steps


def run_step(name, command, cwd, logs):
    path = logs / (name + ".log")
    with path.open("xb") as output:
        try:
            rc = subprocess.run(command, cwd=cwd, stdout=output,
                                stderr=subprocess.STDOUT, check=False).returncode
        except OSError as exc:
            output.write((str(exc) + "\n").encode("utf-8", errors="replace"))
            rc = 127
    return rc


def test_count(log):
    # Do not echo arbitrary subprocess output, even on failure.
    with log.open("rb") as stream:
        stream.seek(max(0, log.stat().st_size - 32768))
        tail = stream.read().decode("utf-8", errors="replace")
    ran = re.search(r"(?m)^Ran (\d+) tests? in ", tail)
    skipped = re.search(r"\bskipped=(\d+)\b", tail)
    return (f" (tests={ran.group(1)}, skipped={skipped.group(1) if skipped else '0'})"
            if ran else "")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", help="Full task-start commit SHA; "
                        "omit to always include Android build")
    args = parser.parse_args()
    temp_root = Path(tempfile.gettempdir()).resolve()
    if temp_root == ROOT or ROOT in temp_root.parents:
        print("FAIL: temporary directory must be outside Git", file=sys.stderr)
        return 2
    logs = Path(tempfile.mkdtemp(prefix="pc1x-checks-", dir=temp_root))
    try:
        head = git("rev-parse", "HEAD")
        dirty = bool(git("status", "--porcelain"))
    except (OSError, subprocess.SubprocessError):
        print(f"FAIL: cannot identify Git checkout; logs={logs}")
        return 2
    build_android = android_needed(args.base)
    print(f"HEAD={head} dirty={str(dirty).lower()} logs={logs}", flush=True)
    failed = []
    steps = plan(build_android)
    for name, command, cwd in steps:
        rc = run_step(name, command, cwd, logs)
        if rc:
            failed.append(name)
        detail = test_count(logs / (name + ".log")) if name == "python-tests" else ""
        print(f"{name}: {'PASS' if rc == 0 else 'FAIL (exit ' + str(rc) + ')'}{detail}",
              flush=True)
    if not build_android:
        print("android: NOT RUN (documentation/queue-only diff)", flush=True)
    print(f"RESULT: {'FAIL' if failed else 'PASS'} "
          f"{len(steps)-len(failed)}/{len(steps)} checks; "
          f"failed={','.join(failed) or 'none'}; logs={logs}", flush=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
