# AI Resume Screener

An AI-powered Applicant Tracking System (ATS) built with Flask and Sentence Transformers that parses PDF/DOCX resumes, scores candidates against job descriptions, and generates hiring recommendations.

**Live Demo:** `[Paste your Railway URL here after deploy]`

## Features

- **Resume Parsing:** Extracts text (including tables), email, phone, and technical skills from `.pdf` and `.docx` resumes.
- **Hybrid Matching:** Scores candidates using `0.70 × semantic similarity` (`all-MiniLM-L6-v2` with TF-IDF fallback) + `0.30 × skill match %`.
- **Hiring Verdicts & Analytics:** Classifies candidates into hiring tiers, compares candidates side by side, displays interactive score charts, and exports results to CSV.
- **Recruiter Auth:** Login-protected dashboard, candidate comparison, and resume viewing/downloading via Flask-Login.

## Tech Stack

- **Backend:** Python, Flask, Flask-Login, Gunicorn, SQLite
- **NLP / ML:** Sentence Transformers (`all-MiniLM-L6-v2`), Scikit-learn (TF-IDF fallback), PyTorch (CPU)
- **Parsing & Charts:** pdfplumber, python-docx, Chart.js
- **Frontend:** HTML, CSS, JavaScript (multi-file drag-and-drop, live search/filter/sort)

## Run Locally

```bash
git clone https://github.com/Pradeep84-blue/AI-Resume-Screener-using-AWS.git
cd AI-Resume-Screener-using-AWS

python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000` in your browser and register a recruiter account (or set `ADMIN_USERNAME` and `ADMIN_PASSWORD` environment variables before starting).

## Deploy on Railway

1. Push this repository to GitHub.
2. Open [railway.app](https://railway.app) → **New Project** → **Deploy from GitHub repo** and select your repository.
3. Under **Variables**, add:

| Variable | Value |
| :--- | :--- |
| `SECRET_KEY` | Any long random string |
| `ADMIN_USERNAME` | Your chosen admin username |
| `ADMIN_PASSWORD` | Your chosen strong admin password |
| `DATA_DIR` | `/data` *(optional, if using a Railway Volume)* |

4. *(Optional, for persistent SQLite + uploads)* Under **Storage / Volume**, mount a volume at `/data` and set `DATA_DIR=/data`.
5. Under **Settings → Networking**, click **Generate Domain** to get your public URL.
