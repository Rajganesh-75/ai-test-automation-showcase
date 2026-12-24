# AI Test Automation Showcase

A small, clean sample of how I structure test automation as a Senior Automation Engineer (SDET) with 13+ years of experience, now specialising in AI-assisted quality engineering.

This repository is a **showcase**, not production code from any employer. It demonstrates the patterns I use at scale:

- **API client with retries and timeouts** (`src/api_client.py`) — transient failures are retried with backoff; real failures surface fast with context.
- **Page Object pattern** (`src/pages/login_page.py`) — locators and actions live in one place; tests read like user behaviour.
- **Failure triage helper** (`src/triage.py`) — classifies a failure as product bug, test bug, environment issue, or flaky, with the evidence used. This mirrors the AI-assisted triage work I do professionally, in miniature and without any proprietary code.
- **Fast, hermetic tests** (`tests/`) — network is mocked, so the suite runs in seconds in CI with no external dependencies.
- **GitHub Actions CI** (`.github/workflows/tests.yml`) — every push runs the suite on Python 3.12.

## Run it

```sh
python3 -m venv .venv
.venv/bin/python3 -m pip install -r requirements.txt
.venv/bin/python3 -m pytest -q
```

## Design choices

- Tests assert behaviour, not implementation details.
- No sleeps: retries use bounded backoff, waits are condition-based.
- Failures carry evidence (status, body excerpt, attempt count) so triage starts from facts.
- Flakiness is treated as a defect in the test system, classified and tracked, not re-run until green.

## Author

V. Raj Ganesh — Senior Automation Engineer (SDET), AI-assisted quality engineering.
Portfolio: https://rajganesh-75.github.io/ · GitHub: https://github.com/Rajganesh-75
