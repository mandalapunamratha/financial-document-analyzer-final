
# Financial Document Analyzer — Fixed

## What this is
A cleaned-up version of the assignment that:
- Runs even if CrewAI is not installed (lite mode).
- Uses CrewAI when available (full mode).
- Provides a clear API and cleanup logic.

## How to run
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
uvicorn app:app --reload --port 8000
```

## Endpoints
- `GET /health`
- `POST /analyze` with form-data file upload `file` (.pdf or .txt)

## Bugs fixed (examples)
- `requirement.txt` -> `requirements.txt` in README
- Handle absence of CrewAI by providing graceful fallback
- Robust PDF extraction via PyPDF2
- Separate agent logic from API

## Submission
Push to GitHub and email the repo link + resume as instructed.

---

## API screenshots

**Health check**
![health](docs/health.png)

**Analyze (sample file)**
![analyze](docs/analyze.png)
