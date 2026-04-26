# Backend Testing Suite

## Setup

Install dependencies:
```bash
pip install -r requirements.txt
```

## Running Tests

Run all tests from the project root:
```bash
pytest tests/ -v
```

Run with coverage report:
```bash
pytest tests/ -v --cov=backend --cov-report=term-missing
```

Run a specific test file:
```bash
pytest tests/test_routes.py -v
pytest tests/test_models.py -v
pytest tests/test_ai_service.py -v
```

Run a specific test class or test:
```bash
pytest tests/test_routes.py::TestAnalyzeRoute -v
pytest tests/test_ai_service.py::TestAIResponseHandling::test_timeout_handled -v
```

## Test Structure

| File | What It Tests |
|---|---|
| `conftest.py` | Shared fixtures (Flask app, test client, sample data) |
| `test_routes.py` | HTTP endpoints — status codes, error handling, filters |
| `test_models.py` | DB model functions — save, retrieve, defaults, integrity |
| `test_ai_service.py` | AI service — input validation, mocked API calls, error cases |

## Test Coverage Summary

### `test_routes.py`
- `GET /` → status running
- `GET /health` → status ok
- `GET /nonexistent` → 404 JSON error
- `DELETE /health` → 405
- `POST /api/analyze` with missing/empty/too-long message → 400
- `GET /api/requirements` → list response
- `GET /api/stats` → stats with priority/type breakdown
- `GET /api/requirements/999999` → 404
- Filter by priority, type, search term

### `test_models.py`
- Save valid, minimal, and empty requirement
- Get all requirements returns list
- Get by ID (existing and non-existing)
- Default `status=Pending` applied
- All priorities are valid enum values

### `test_ai_service.py`
- Empty / whitespace / None input → `empty_input` error
- Placeholder API key → rejected
- Mocked successful response → parsed correctly
- Invalid priority in response → corrected to `P2`
- Timeout → `timeout` error
- Connection failure → `connection_failed` error

## Notes

- Tests use a **temporary SQLite database** (auto-deleted after each test run)
- AI API calls are **fully mocked** — no real API key needed for tests
- The `DB_PATH_OVERRIDE` environment variable is set in `conftest.py` to isolate test data
