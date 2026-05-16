# AI Database Analyzer

[![Python](https://img.shields.io/badge/Python-3.9%2B-blue)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.128-green)](https://fastapi.tiangolo.com/)
[![Ollama](https://img.shields.io/badge/Ollama-Gemma%204-orange)](https://ollama.com/)

Production-ready **AI-powered MySQL database analyzer** that runs entirely on your machine. Connect to a local MySQL database, introspect the schema automatically, and get AI-generated analysis, index recommendations, query optimization, and natural-language-to-SQL — powered by **Ollama Gemma 4** with no cloud API required.

---

## Why This Project?

| Industry Problem | How This Tool Helps |
|------------------|---------------------|
| Slow queries & missing indexes | AI suggests `CREATE INDEX` and rewritten SQL |
| No dedicated DBA on team | Automated schema audit on demand |
| Complex schemas hard to understand | Explains tables, FKs, and relationships |
| Cloud AI blocked by compliance | 100% local — MySQL + Ollama on localhost |
| Developers write inefficient SQL | `POST /optimize-query` with schema-aware hints |

---

## Features

- **Schema introspection** — tables, columns, indexes, foreign keys, row counts
- **AI schema analysis** — normalization, performance, security recommendations
- **Query optimization** — compact schema + focused prompts for faster responses
- **Natural language → SQL** — generates valid MySQL from plain English
- **Health checks** — verifies MySQL and Ollama in one call
- **Modular architecture** — routes → services → engine (FastAPI best practices)

---

## Architecture

```
Client (curl / Swagger)
        │
        ▼
┌───────────────────┐
│   FastAPI (8000)  │
│  routes → services│
└─────────┬─────────┘
          │
    ┌─────┴─────┐
    ▼           ▼
┌────────┐  ┌──────────────┐
│ MySQL  │  │ Ollama :11434│
│  8.x   │  │  gemma4:e4b  │
└────────┘  └──────────────┘
```

**Request flow:** HTTP → Route → Service → `SchemaReader` / `OllamaEngine` → JSON response

---

## Tech Stack

| Layer | Technology |
|-------|------------|
| API | FastAPI + Uvicorn |
| Database | MySQL 8 + SQLAlchemy + PyMySQL |
| AI | Ollama + Gemma 4 (`gemma4:e4b`) |
| Config | python-dotenv |
| Validation | Pydantic v2 |

---

## Project Structure

```
dbOptimizer/
├── app/
│   ├── main.py              # FastAPI entry point
│   ├── config.py            # Environment settings
│   ├── db.py                # MySQL connection pool
│   ├── schema_reader.py     # Schema introspection
│   ├── ai_engine.py         # Ollama API client
│   ├── prompts.py           # AI prompt templates
│   ├── logger.py            # Logging
│   ├── models/              # Pydantic request/response schemas
│   ├── services/            # Business logic
│   └── routes/              # API endpoints
├── docs/
│   └── project-guide.html   # Full project summary (open in browser)
├── requirements.txt
├── .env.example             # Copy to .env (never commit .env)
└── README.md
```

---

## Prerequisites

1. **Python 3.9+** (3.10+ recommended)
2. **MySQL 8** with a database to analyze
3. **[Ollama](https://ollama.com)** installed
4. **Gemma 4 model** pulled locally

---

## Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/dbOptimizer.git
cd dbOptimizer
```

### 2. Create virtual environment

```bash
python3 -m venv venv
source venv/bin/activate        # macOS / Linux
# venv\Scripts\activate         # Windows
pip install -r requirements.txt
```

### 3. Configure environment

```bash
cp .env.example .env
```

Edit `.env` with your credentials:

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=testdb

OLLAMA_URL=http://localhost:11434/api/generate
MODEL=gemma4:e4b

OLLAMA_TIMEOUT=300
OLLAMA_NUM_PREDICT=512
```

### 4. Start Ollama

```bash
ollama pull gemma4:e4b
ollama serve
```

> **macOS tip:** Quit the menu-bar Ollama app before running `ollama serve` in a terminal, or you will get `address already in use`.

### 5. Prepare MySQL

```sql
CREATE DATABASE IF NOT EXISTS testdb;
```

### 6. Run the API

```bash
uvicorn app.main:app --reload
```

- **Swagger UI:** http://localhost:8000/docs  
- **Project guide:** open `docs/project-guide.html` in a browser

---

## API Endpoints

| Method | Endpoint | Description | Typical time |
|--------|----------|-------------|--------------|
| GET | `/` | API info | instant |
| GET | `/schema` | Full database schema (JSON) | &lt; 2s |
| GET | `/analyze` | AI schema analysis | 1–5 min |
| POST | `/optimize-query` | SQL optimization suggestions | 30–90s |
| POST | `/generate-sql` | Natural language → SQL | 30–90s |
| POST | `/health` | MySQL + Ollama health | &lt; 5s |

---

## API Examples

### Health check

```bash
curl -X POST http://localhost:8000/health
```

### Get schema

```bash
curl http://localhost:8000/schema
```

### Analyze database (AI)

```bash
curl http://localhost:8000/analyze
```

### Optimize a SQL query

```bash
curl -X POST http://localhost:8000/optimize-query \
  -H "Content-Type: application/json" \
  -d '{"sql": "SELECT * FROM users WHERE email = \"test@example.com\""}'
```

### Generate SQL from natural language

```bash
curl -X POST http://localhost:8000/generate-sql \
  -H "Content-Type: application/json" \
  -d '{"prompt": "List all users with their order count in the last 30 days"}'
```

---

## Testing Checklist

Run these in order after setup:

- [ ] `curl http://localhost:11434/api/tags` — Ollama lists `gemma4:e4b`
- [ ] `curl -X POST http://localhost:8000/health` — both DB and Ollama healthy
- [ ] `curl http://localhost:8000/schema` — returns tables JSON
- [ ] `curl -X POST http://localhost:8000/optimize-query ...` — returns suggestions (wait up to 2 min)
- [ ] Open http://localhost:8000/docs — test endpoints in Swagger UI

---

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DB_HOST` | `localhost` | MySQL host |
| `DB_PORT` | `3306` | MySQL port |
| `DB_USER` | `root` | MySQL username |
| `DB_PASSWORD` | — | MySQL password |
| `DB_NAME` | `testdb` | Database to analyze |
| `OLLAMA_URL` | `http://localhost:11434/api/generate` | Ollama generate endpoint |
| `MODEL` | `gemma4:e4b` | Ollama model tag |
| `OLLAMA_TIMEOUT` | `300` | HTTP read timeout (seconds) |
| `OLLAMA_NUM_PREDICT` | `512` | Max tokens generated (lower = faster) |

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `Read timed out` on AI endpoints | Increase `OLLAMA_TIMEOUT=600`; warm up model with a short Ollama curl first |
| `address already in use` (11434) | Quit Ollama menu-bar app; run only one `ollama serve` |
| `/api/generate` fails in browser | Endpoint requires **POST** with JSON — use curl or Swagger |
| `Can't connect to MySQL` | Check credentials in `.env`; verify DB exists |
| `503 Ollama API error` | Ensure `ollama serve` is running and model is pulled |
| First request very slow | Normal — Gemma 4 loads into RAM on first inference (~9.6 GB) |

### Warm up Ollama before API calls

```bash
curl -X POST http://localhost:11434/api/generate \
  -H "Content-Type: application/json" \
  -d '{"model":"gemma4:e4b","prompt":"OK","stream":false,"options":{"num_predict":5}}'
```

---

## How It Works

1. **SchemaReader** uses SQLAlchemy Inspector to read tables, columns, indexes, and foreign keys.
2. **Prompt templates** (`prompts.py`) format schema + user input for the AI task.
3. **OllamaEngine** sends a POST to Ollama with `num_predict` limits for faster CPU inference.
4. For **query optimization**, only tables referenced in the SQL are sent (compact schema) to reduce prompt size and timeout risk.

---

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Commit changes: `git commit -m "Add my feature"`
4. Push: `git push origin feature/my-feature`
5. Open a Pull Request

---

## License

MIT

---

## Author Notes

- Never commit `.env` — it contains database passwords.
- Use `.env.example` as the template for new developers.
- See `docs/project-guide.html` for a visual project summary with industry context.
