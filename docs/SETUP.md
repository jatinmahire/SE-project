# Setup Guide — AI Requirements Engineering System

This guide walks through environment setup, configuration, and running the system for the first time.

---

## Prerequisites

| Requirement | Version | Notes |
|-------------|---------|-------|
| Python | 3.9+ | `python --version` to check |
| pip | Latest | Bundled with Python |
| An AI API key | — | NVIDIA NIM (free tier) or OpenAI |

No MySQL or PostgreSQL needed — the project uses **SQLite** (file-based, zero config).

---

## 1. Project Structure

After cloning, you should have:

```
ai-requirements-system/
├── backend/
├── frontend/
├── database/
├── tests/
├── .env              ← you will create this
├── requirements.txt
└── README.md
```

---

## 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

Core packages installed:

| Package | Purpose |
|---------|---------|
| `flask` | Web framework |
| `flask-cors` | Cross-origin request support |
| `python-dotenv` | `.env` file loading |
| `requests` | HTTP calls to AI API |
| `pytest` | Test runner |

---

## 3. Configure Environment Variables

Create a `.env` file in the project root:

```bash
# From the project root
copy .env.example .env     # Windows
cp .env.example .env       # macOS/Linux
```

Then edit `.env`:

```env
# ── AI Service ──────────────────────────────────────
# Option A: NVIDIA NIM (free tier — recommended)
API_KEY=nvapi-xxxxxxxxxxxxxxxxxxxxxxxxxxxx
API_URL=https://integrate.api.nvidia.com/v1/chat/completions
AI_MODEL=meta/llama-3.1-8b-instruct

# Option B: OpenAI
# API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxx
# API_URL=https://api.openai.com/v1/chat/completions
# AI_MODEL=gpt-4o-mini

AI_TIMEOUT=30

# ── Server ──────────────────────────────────────────
PORT=5000
FLASK_ENV=development

# ── Database (SQLite — no config needed) ────────────
# DB_PATH_OVERRIDE=            # Optional: override DB file path (used in tests)
```

### Getting a Free NVIDIA NIM API Key

1. Go to [https://build.nvidia.com](https://build.nvidia.com)
2. Sign up / log in
3. Navigate to **API Keys** → **Generate Key**
4. Copy and paste into `.env` as `API_KEY`

---

## 4. Database Initialization

The database initializes **automatically** when the server starts. The SQLite file is created at:

```
database/app.db
```

Schema is sourced from `database/schema.sql` and creates two tables:

- **`requirements`** — stores all AI-generated requirement records
- **`chat_history`** — stores conversation messages linked to requirements

To manually reinitialize (wipe and recreate):

```bash
# Delete the DB file and restart the server
del database\app.db        # Windows
rm database/app.db         # macOS/Linux
python backend/app.py      # Reinitializes on startup
```

---

## 5. Running the Server

```bash
python backend/app.py
```

Expected startup output:

```
Database initialized at: .../database/app.db
2025-04-27 01:00:00 [INFO] Starting server on port 5000
 * Running on http://127.0.0.1:5000
```

### Available Pages

| URL | Page |
|-----|------|
| `http://localhost:5000/` | Landing page |
| `http://localhost:5000/chat` | AI chat interface |
| `http://localhost:5000/dashboard` | Requirements dashboard |
| `http://localhost:5000/health` | Health check (JSON) |

---

## 6. Running Tests

```bash
cd backend
pytest ../tests/ -v
```

Tests use an **in-memory / temp SQLite database** via `DB_PATH_OVERRIDE` — they never touch `app.db`.

Expected output:

```
tests/test_api.py::test_health_check           PASSED
tests/test_api.py::test_analyze_missing_field  PASSED
tests/test_api.py::test_analyze_empty_message  PASSED
...
```

---

## 7. Common Issues

### `ModuleNotFoundError: No module named 'flask'`

```bash
pip install -r requirements.txt
```

### `Database connection error` / `app.db not found`

The `database/` folder must exist. Create it if missing:

```bash
mkdir database    # macOS/Linux
mkdir database    # Windows
```

Then restart the server — it will create `app.db` automatically.

### `API key not configured` error from `/api/analyze`

Ensure `.env` is in the **project root** (same level as `README.md`) and contains a valid `API_KEY`. The server reads `.env` at startup via `python-dotenv`.

### `Cannot reach AI service` / `connection_failed`

- Check internet connectivity
- Verify `API_URL` in `.env` matches your provider
- Try a quick `curl` test:
  ```bash
  curl https://integrate.api.nvidia.com/v1/models -H "Authorization: Bearer $API_KEY"
  ```

### Port already in use

Change the port in `.env`:

```env
PORT=5001
```

Or kill the process using port 5000:

```bash
# Windows
netstat -ano | findstr :5000
taskkill /PID <pid> /F

# macOS/Linux
lsof -ti:5000 | xargs kill
```

---

## 8. Environment Variable Reference

| Variable | Default | Required | Description |
|----------|---------|----------|-------------|
| `API_KEY` | — | ✅ Yes | AI service API key |
| `API_URL` | OpenAI URL | ✅ Yes | AI API endpoint |
| `AI_MODEL` | `gpt-4o-mini` | No | Model identifier |
| `AI_TIMEOUT` | `30` | No | Seconds before timeout |
| `PORT` | `5000` | No | Flask server port |
| `FLASK_ENV` | `development` | No | `development` or `production` |
| `DB_PATH_OVERRIDE` | — | No | Override DB path (testing only) |
