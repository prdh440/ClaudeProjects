# KEDB Assistant

AI-powered resolution tool that searches a Known Error Database (KEDB) and historical incident records to answer any problem statement you throw at it.

## How it works

1. You describe a problem in plain language
2. The backend uses **fuzzy matching** (rapidfuzz) to find the most relevant KEDB entries and past incidents
3. An **AI resolver** (Claude Opus 4.8) synthesises those matches into a clear resolution with workaround and permanent fix
4. If no API key is provided it still returns the top fuzzy-matched results without AI synthesis

---

## Project structure

```
KEDB-Assistant/
├── data/
│   ├── sample_kedb.json        # 10 known error entries
│   └── sample_incidents.json   # 12 past incident resolutions
├── backend/
│   ├── main.py                 # FastAPI entry point
│   ├── config.py               # Settings (.env)
│   ├── database.py             # SQLite + SQLAlchemy session
│   ├── models/
│   │   ├── db_models.py        # ORM tables
│   │   └── schemas.py          # Pydantic schemas
│   ├── routers/
│   │   ├── search.py           # POST /api/search/
│   │   ├── kedb.py             # CRUD /api/kedb/
│   │   ├── incidents.py        # CRUD /api/incidents/
│   │   └── imports.py          # Bulk import + seed
│   └── services/
│       ├── matcher.py          # rapidfuzz search
│       └── ai_resolver.py      # Claude AI synthesis
└── frontend/
    ├── src/
    │   ├── pages/Search.jsx    # Main search UI
    │   ├── pages/KEDB.jsx      # Browse known errors
    │   ├── pages/Incidents.jsx # Browse incident history
    │   └── components/ResolutionCard.jsx
    └── package.json
```

---

## Setup

### 1. Backend

```bash
cd d:\KEDB-Assistant

# Create and activate virtualenv (optional but recommended)
python -m venv .venv
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy the example env file and add your Anthropic key
copy .env.example .env
# Edit .env and set ANTHROPIC_API_KEY=sk-ant-...

# Start the API server
uvicorn backend.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`.  
Interactive docs: `http://localhost:8000/docs`

### 2. Load sample data

After starting the backend, either:

- Click **"Load Sample Data"** on the Search page, or
- Call the API directly: `curl -X POST http://localhost:8000/api/import/seed`

### 3. Frontend

```bash
cd d:\KEDB-Assistant\frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

---

## Environment variables (`.env`)

| Variable | Default | Description |
|---|---|---|
| `ANTHROPIC_API_KEY` | — | Required for AI synthesis (optional: falls back to fuzzy-only) |
| `DATABASE_URL` | `sqlite:///./kedb.db` | SQLAlchemy DB URL |
| `TOP_N_CANDIDATES` | `5` | Number of fuzzy matches sent to AI |
| `MIN_FUZZY_SCORE` | `40` | Minimum score (0–100) to include a match |

---

## API endpoints

| Method | Path | Description |
|---|---|---|
| POST | `/api/search/` | Main problem search |
| GET | `/api/kedb/` | List all KEDB entries |
| POST | `/api/kedb/` | Create KEDB entry |
| PUT | `/api/kedb/{id}` | Update KEDB entry |
| DELETE | `/api/kedb/{id}` | Delete KEDB entry |
| GET | `/api/incidents/` | List all incidents |
| POST | `/api/incidents/` | Create incident |
| DELETE | `/api/incidents/{id}` | Delete incident |
| POST | `/api/import/seed` | Load bundled sample data |
| POST | `/api/import/kedb` | Upload KEDB JSON file |
| POST | `/api/import/incidents` | Upload incidents JSON file |
