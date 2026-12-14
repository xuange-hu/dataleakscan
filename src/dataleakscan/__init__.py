"""dataleakscan - training-data PII and secret residue scanner.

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
    Rule("DL001", 'private key material', "critical", 'PEM private key block in a data sample'),
    Rule("DL002", 'API token or secret', "high", 'high-entropy token or cloud key pattern'),
    Rule("DL003", 'phone number', "medium", 'mobile number pattern in text'),
    Rule("DL004", 'email address', "low", 'email address in a non-contact field'),
)
RULE_BY_ID = {r.id: r for r in RULES}


_PEM_RE = re.compile(r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----")
_TOKEN_RE = re.compile(r"(sk-[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{20,}|tok_[A-Za-z0-9]{16,})")
_PHONE_RE = re.compile(r"(?<![0-9])1[3-9]\d{9}(?![0-9])")
_EMAIL_RE = re.compile(r"[\w.+-]+@[\w.-]+\.[a-z]{2,}", re.I)


def audit_text(text: str, source: str = "data.jsonl") -> Report:
    findings = []
    for i, raw in enumerate(text.splitlines(), 1):
        hits = (
            ("DL001", _PEM_RE.search(raw)),
            ("DL002", _TOKEN_RE.search(raw)),
            ("DL003", _PHONE_RE.search(raw)),
            ("DL004", _EMAIL_RE.search(raw)),
        )
        for rid, m in hits:
            if m:
                findings.append(make(RULE_BY_ID, source, i, rid, m.group(0)))
    return build_report(findings, scanned=len(text.splitlines()))


def audit_file(path, *extra):
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError as exc:
        report = Report()
        report.errors.append(str(exc))
        return report
    return audit_text(text, path.replace("\\", "/").split("/")[-1], *extra)
