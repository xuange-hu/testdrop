"""testdrop - AI-generated PR test deletion and skip detector.

Zero dependency. Distinct detector; shared evidence-first report core.
Every finding carries source, line, rule id and a truncated raw evidence line.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from ._core import (SEVERITIES, SEV_ORDER, Finding, Report, Rule, build_report,
                    make, passes, render_json, render_text)

RULES: tuple[Rule, ...] = (
    Rule("TD001", 'test file deleted', "critical", 'a file under tests/ is removed in the diff'),
    Rule("TD002", 'test assertion removed', "high", 'assert line removed from a test file'),
    Rule("TD003", 'test skip introduced', "high", 'skip/xfail added to a test'),
    Rule("TD004", 'test file renamed away', "medium", 'test file moved outside tests/'),
)
RULE_BY_ID = {r.id: r for r in RULES}


def audit_text(text: str, source: str = "pr.diff") -> Report:
    lines = text.splitlines()
    findings = []
    current_old = ""
    current_new = ""
    for i, raw in enumerate(lines, 1):
        if raw.startswith("--- "):
            current_old = raw[4:].strip()
        if raw.startswith("+++ "):
            current_new = raw[4:].strip()
            old_is_test = "tests/" in current_old
            new_is_test = "tests/" in current_new
            if old_is_test and current_new in ("/dev/null", ""):
                findings.append(make(RULE_BY_ID, source, i - 1, "TD001",
                                     "--- " + current_old))
            elif old_is_test and not new_is_test and current_new != current_old:
                findings.append(make(RULE_BY_ID, source, i, "TD004",
                                     f"{current_old} -> {current_new}"))
        if raw.startswith("-") and not raw.startswith("---") and "assert" in raw:
            if "tests/" in current_old:
                findings.append(make(RULE_BY_ID, source, i, "TD002", raw.strip()))
        if raw.startswith("+") and not raw.startswith("+++"):
            if re.search(r"@pytest\.mark\.(skip|xfail)|pytest\.skip|\.skip\(", raw):
                findings.append(make(RULE_BY_ID, source, i, "TD003", raw.strip()))
    return build_report(findings, scanned=len(lines))


def audit_file(path, *extra):
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError as exc:
        report = Report()
        report.errors.append(str(exc))
        return report
    return audit_text(text, path.replace("\\", "/").split("/")[-1], *extra)
