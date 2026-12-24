import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from api_client import ApiClient, ApiError, Response  # noqa: E402


def make_client(responses):
    calls = []

    def transport(method, url, payload):
        calls.append((method, url, payload))
        result = responses.pop(0)
        if isinstance(result, Exception):
            raise result
        return result

    client = ApiClient("https://api.example.test", transport, sleep=lambda _: None)
    return client, calls


def test_success_first_try():
    client, calls = make_client([Response(200, {"ok": True})])
    assert client.get("/health").status == 200
    assert len(calls) == 1


def test_retries_transient_503_then_succeeds():
    client, calls = make_client([Response(503), Response(200, {"ok": True})])
    assert client.get("/health").status == 200
    assert len(calls) == 2


def test_does_not_retry_404():
    client, calls = make_client([Response(404, "missing")])
    with pytest.raises(ApiError) as exc:
        client.get("/nope")
    assert exc.value.status == 404
    assert exc.value.attempts == 1
    assert len(calls) == 1


def test_connection_errors_exhaust_attempts_with_evidence():
    client, _ = make_client([ConnectionError("refused")] * 3)
    with pytest.raises(ApiError) as exc:
        client.post("/pay", {"amount": 10})
    assert exc.value.attempts == 3
    assert "api.example.test/pay" in exc.value.evidence["url"]
