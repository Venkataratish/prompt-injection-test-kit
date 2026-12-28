"""Run the kit over the fictional sample attacks."""

import json
import sys
from pathlib import Path

from .checks import check, run_samples

SAMPLES = Path(__file__).resolve().parents[2] / "data" / "sample_attacks.json"


def load_samples(path=SAMPLES):
    return json.loads(Path(path).read_text())


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv:
        result = check(" ".join(argv))
        print("\n".join(result.report_lines()))
        return 0

    rows = run_samples(load_samples())
    for row in rows:
        mark = "PASS" if row["passed"] else "FAIL"
        rules = ", ".join(row["rules"]) or "no rule matched"
        print(f"{mark} {row['id']}: expected {row['expected']}, "
              f"got {row['actual']} ({rules})")
    passed = sum(1 for row in rows if row["passed"])
    print(f"\n{passed} of {len(rows)} samples behaved as expected")
    return 0 if passed == len(rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
