"""Fail if Bandit reports more occurrences than the reviewed test results."""

import json
import subprocess
from collections import Counter
from pathlib import Path


def finding_key(finding):
    source_line = ""
    for line in finding["code"].splitlines():
        number, _, code = line.partition(" ")
        if int(number) == finding["line_number"]:
            source_line = code.strip()
            break
    return (
        finding["filename"],
        finding["test_id"],
        finding["issue_text"],
        finding["issue_severity"],
        finding["issue_confidence"],
        source_line,
    )


def main():
    report = subprocess.run(
        ["bandit", "-r", "tests", "-f", "json"],
        stdout=subprocess.PIPE,
        text=True,
        check=False,
    )
    if report.returncode not in (0, 1):
        print(report.stdout, end="")
        return report.returncode

    current = json.loads(report.stdout)
    if current["errors"] or report.returncode != bool(current["results"]):
        print(report.stdout, end="")
        return 1

    baseline_path = Path("evidence/bandit-tests.json")
    baseline = json.loads(baseline_path.read_text(encoding="utf-8"))
    reviewed = Counter(map(finding_key, baseline["results"]))

    print(f"Bandit findings in tests: {len(current['results'])}")
    new_count = 0
    for finding in current["results"]:
        key = finding_key(finding)
        if reviewed[key]:
            reviewed[key] -= 1
        else:
            print(
                f"{finding['filename']}:{finding['line_number']}: "
                f"{finding['test_id']} {finding['issue_text']}"
            )
            new_count += 1
    print(f"Findings beyond the reviewed list: {new_count}")
    return int(new_count > 0)


if __name__ == "__main__":
    raise SystemExit(main())
