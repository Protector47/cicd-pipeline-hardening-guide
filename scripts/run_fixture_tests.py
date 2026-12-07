#!/usr/bin/env python3
"""Run check_workflows against fixtures and compare with tests/fixtures/expected.yaml."""
import sys
from collections import Counter
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_workflows import check_file  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
FIX = ROOT / "tests" / "fixtures"


def main() -> int:
    expected = yaml.safe_load((FIX / "expected.yaml").read_text(encoding="utf-8"))
    failures = 0
    for path in sorted((FIX / "good").glob("*.yml")):
        got = check_file(path)
        if got:
            failures += 1
            print(f"FAIL good/{path.name}: expected no findings, got {[f['control'] for f in got]}")
        else:
            print(f"ok   good/{path.name}")
    for path in sorted((FIX / "bad").glob("*.yml")):
        want = Counter(expected.get(path.name, []))
        got = Counter(f["control"] for f in check_file(path))
        if not want:
            failures += 1
            print(f"FAIL bad/{path.name}: no entry in expected.yaml")
        elif got != want:
            failures += 1
            print(f"FAIL bad/{path.name}: want {dict(want)}, got {dict(got)}")
        else:
            print(f"ok   bad/{path.name} {dict(got)}")
    print("PASS" if not failures else f"{failures} fixture(s) failed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
