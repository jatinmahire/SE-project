# 🤖 AI Requirements Engineering System

An intelligent system that converts natural language software requirements into structured, formal specifications using AI and JML (Java Modeling Language).

## 🎯 Project Overview

This project bridges the gap between **informal user requirements** and **formal software specifications** using AI. It's built on Software Engineering principles like Design by Contract, Formal Methods, and Hoare Logic.

## ✨ Features

- 💬 **AI-Powered Chat** — Convert natural language to structured requirements
- 📊 **Developer Dashboard** — View, filter, and analyze requirements
- 🔬 **JML Formal Specifications** — Auto-generate preconditions/postconditions
- 📈 **Analytics Charts** — Visualize priority and type distribution
- 🔍 **Smart Filtering** — Search and filter by priority/type/status
- ✅ **Acceptance Criteria** — Auto-generated testable conditions
- 🛡️ **Production-Ready** — Error handling, logging, validation
- 🧪 **Tested** — Comprehensive pytest test suite

## 🏗️ Architecture

```
ai-requirements-system/
├── backend/
│   ├── app.py                      # Flask app, blueprints, error handlers
│   ├── models/
│   │   ├── db.py                   # SQLite connection & init
│   │   ├── requirement_model.py    # CRUD operations
│   │   └── __init__.py
│   ├── routes/
│   │   ├── analyze_route.py        # POST /api/analyze
│   │   ├── requirements_route.py   # GET /api/requirements, /stats
│   │   └── __init__.py
│   └── services/
│       └── ai_service.py           # AI API integration + JML prompt
├── frontend/
│   ├── pages/
│   │   ├── index.html              # Landing page
│   │   ├── chat.html               # AI chat interface
│   │   └── dashboard.html          # Requirements dashboard
│   └── css/
│       ├── style.css
│       └── chat.css
├── database/
│   ├── schema.sql                  # SQLite schema
│   └── app.db                      # Auto-created on first run
├── tests/
│   └── test_api.py
├── .env                            # Environment variables (not committed)
├── requirements.txt
└── README.md
```

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- An OpenAI-compatible API key (NVIDIA NIM, OpenAI, etc.)

### 1. Clone & Install

```bash
git clone <repo-url>
cd ai-requirements-system
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env with your API key
```

```env
API_KEY=your_api_key_here
API_URL=https://integrate.api.nvidia.com/v1/chat/completions
AI_MODEL=meta/llama-3.1-8b-instruct
DB_HOST=localhost
PORT=5000
FLASK_ENV=development
```

### 3. Run the Server

```bash
cd backend
python app.py
```

Visit: `http://localhost:5000`

## 🌐 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/analyze` | Submit a requirement for AI processing |
| `GET` | `/api/requirements` | List all requirements (supports filtering) |
| `GET` | `/api/requirements/<id>` | Fetch a single requirement |
| `GET` | `/api/stats` | Aggregated priority/type/status stats |
| `GET` | `/health` | Health check |

### Filtering Examples

```
GET /api/requirements?priority=P0
GET /api/requirements?type=Feature&status=Pending
GET /api/requirements?search=authentication
GET /api/requirements?priority=P1&search=login
```

## 📦 Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3, Flask, Flask-CORS |
| Database | SQLite (via `sqlite3`) |
| AI | OpenAI-compatible API (NVIDIA NIM / OpenAI) |
| Frontend | HTML5, Vanilla CSS, Vanilla JS |
| Testing | pytest |

## 🧪 Running Tests

```bash
cd backend
pytest ../tests/ -v
```

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.
