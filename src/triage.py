"""Failure triage classifier (miniature of AI-assisted triage).

Given the evidence from a failed test, classify it so a human (or an AI
agent) starts from a labelled hypothesis instead of a raw stack trace.
Rules are deliberately transparent: every classification returns its reasons.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class TriageResult:
    category: str  # product_bug | test_bug | environment | flaky
    reasons: list[str]


def classify_failure(
    *,
    status: int | None = None,
    error_text: str = "",
    passed_on_retry: bool = False,
    locator_found: bool | None = None,
) -> TriageResult:
    text = error_text.lower()
    reasons: list[str] = []

    if passed_on_retry:
        reasons.append("passed on retry with no code change")
        return TriageResult("flaky", reasons)

    if status in {502, 503, 504} or "connection" in text or "timeout" in text:
        reasons.append(f"transient infrastructure signal (status={status})")
        return TriageResult("environment", reasons)

    if locator_found is False or "no such element" in text or "locator" in text:
        reasons.append("element/locator not found — UI or test needs updating")
        return TriageResult("test_bug", reasons)

    if status is not None and 400 <= status < 500:
        reasons.append(f"client error {status} on a valid request")
        return TriageResult("product_bug", reasons)

    if "assert" in text:
        reasons.append("assertion mismatch with no infrastructure signal")
        return TriageResult("product_bug", reasons)

    reasons.append("no strong signal; needs human review")
    return TriageResult("test_bug", reasons)
