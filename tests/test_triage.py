import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from triage import classify_failure  # noqa: E402


def test_passed_on_retry_is_flaky():
    assert classify_failure(passed_on_retry=True).category == "flaky"


def test_503_is_environment():
    assert classify_failure(status=503).category == "environment"


def test_missing_locator_is_test_bug():
    result = classify_failure(locator_found=False, error_text="no such element")
    assert result.category == "test_bug"
    assert result.reasons


def test_400_on_valid_request_is_product_bug():
    assert classify_failure(status=400).category == "product_bug"
