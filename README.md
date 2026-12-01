# LegalMetrix — AI Legal Metrology Compliance Platform

**LegalMetrix** (`legal-metrology-ai`) is a Flask-based AI inspection and compliance auditing platform built around India's **Legal Metrology Act, 2009** and **Legal Metrology (Packaged Commodities) Rules, 2011**. It helps field inspectors and administrators audit packaged commodity labels via OCR, deterministic rule verification, master SKU cross-checking, ML risk scoring, manufacturer-level repeat violation tracking, and statutory RAG explanations.

---

## Key Features

- **Image Preprocessing & OCR Pipeline** (`services/ocr_service.py`)
  - OpenCV preprocessing (rescaling, grayscale conversion, CLAHE contrast enhancement, Gaussian denoising, sharpening) and Tesseract OCR (`pytesseract`).
  - Laplacian blur variance and misprinting/legibility quality scoring.
- **Semantic Declaration Extraction & Rule Engine** (`services/semantic_extractor.py`, `services/compliance_engine.py`)
  - Context-aware extraction with nutritional-panel filtering for mandatory label declarations:
    - Common/generic commodity name (`Rule 6(1)(a)`)
    - Maximum Retail Price / MRP
    - Net quantity with unit normalization (`g`, `kg`, `ml`, `L`, `N`)
    - Month & year of manufacture/packing (`MM/YYYY` validation)
    - Manufacturer / packer name and address (`Rule 6(1)(b)`)
    - Consumer care contact details (phone/email)
- **Master Product Registry Comparison** (`services/master_dataset_service.py`, `services/reference_data_service.py`)
  - Fuzzy matching (`rapidfuzz`) against registered product SKUs and cached JSON reference profiles (`data/reference_profiles/`) to detect MRP overcharges, net quantity deficits, and manufacturer address mismatches.
- **ML Risk Scoring** (`services/ml_risk_service.py`)
  - `scikit-learn` Random Forest Classifier scoring each scan as **Low Risk**, **Medium Risk**, or **High Risk** using missing/found declaration counts, OCR confidence, and prior violation signals.
- **Statutory RAG & Legal Assistant** (`services/legal_document_ingestion.py`, `services/rag_service.py`, `services/ollama_service.py`)
  - TF-IDF + cosine similarity retrieval over Department of Consumer Affairs (DCA) statutory chunks.
  - Optional local **Ollama** integration (`qwen2.5vl:7b` by default) with deterministic statutory fallback for citation-backed compliance explanations and an interactive `/api/chat` legal assistant.
- **Manufacturer Portfolio Risk & Repeat Violation Engine** (`services/manufacturer_risk_service.py`)
  - Aggregates violations across products by normalized manufacturer identity, computes weighted risk scores (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`), detects recurring patterns, and flags repeat violators (`FLAGGED_FOR_REVIEW`).
- **Automated PDF Reporting** (`services/report_service.py`)
  - Exports per-scan combined inspection reports (`/download-report/<scan_id>`) and full departmental summaries (`/download-department-pdf`) using ReportLab.
- **Role-Based Web Portal** (`app.py`, `services/db_service.py`)
  - SQLite-backed (`legal_metrology.db`) dashboards and workflows for Administrators and Field Inspectors: Scan Audit, History, Inspections, Violations, Reports, Feedback, Manufacturer Risk Profiles, and Legal Knowledge Base Administration.

---

## Tech Stack

- **Backend:** Python 3.10+, Flask, Gunicorn, SQLite
- **Computer Vision & OCR:** OpenCV (`opencv-python-headless`), Tesseract OCR (`pytesseract`), Pillow
- **ML & NLP:** `scikit-learn`, `numpy`, `rapidfuzz`
- **Local AI (Optional):** Ollama (`requests`)
- **PDF Generation:** ReportLab
- **Frontend:** Jinja2 templates, vanilla CSS/JS, Three.js, React 18 (CDN)

---

## Project Structure

```text
legal-metrology/
├── app.py                              # Flask application, routes, and role-scoped workflows
├── requirements.txt                    # Python dependencies
├── Dockerfile                          # Production container (Python 3.10 + Tesseract + Gunicorn)
├── run.sh                              # Local macOS startup script (port 5001)
├── legal_metrology.db                  # SQLite database (auto-initialized on startup)
├── .github/workflows/keep_alive.yml    # Scheduled ping workflow for Render deployment
├── data/
│   ├── legal_documents/                # DCA statutory reference documents
│   ├── legal_vector_index/             # Serialized legal chunk index
│   └── reference_profiles/             # Cached product reference JSON profiles
├── scripts/
│   └── regression_test.py              # Compliance engine regression test suite
├── services/
│   ├── compliance_engine.py            # Rule evaluation & master dataset comparison
│   ├── db_service.py                   # SQLite CRUD, schema init, and demo user auth
│   ├── legal_document_ingestion.py     # Statutory corpus chunking & TF-IDF retrieval
│   ├── legal_kb_service.py             # Structured legal rules & update checks
│   ├── manufacturer_risk_service.py    # Manufacturer-level cumulative risk & repeat violations
│   ├── master_dataset_service.py       # Registered packaged commodities dataset & matching
│   ├── ml_risk_service.py              # Random Forest compliance risk classifier
│   ├── ocr_service.py                  # OpenCV preprocessing & Tesseract OCR
│   ├── ollama_service.py               # Optional Ollama LLM integration & fallback synthesis
│   ├── rag_service.py                  # Statutory RAG pipeline & chat query handler
│   ├── reference_data_service.py       # Dynamic product reference profile cache manager
│   ├── report_service.py               # ReportLab PDF generation
│   └── semantic_extractor.py           # Context-aware label field extraction
├── static/                             # CSS, JS (Three.js, React components), images
└── templates/                          # Base layout, AI assistant widget, and page templates
```

---

## Getting Started

### Prerequisites

- Python **3.10+**
- **Tesseract OCR** installed on your system:
  - **macOS:** `brew install tesseract`
  - **Ubuntu/Debian:** `sudo apt-get install tesseract-ocr tesseract-ocr-eng`
- *(Optional)* **Ollama** running locally if you want LLM-generated statutory narratives (`ollama pull qwen2.5vl:7b`).

### Local Setup

```bash
git clone https://github.com/abhinavmishra306500-glitch/legal-metrology-ai.git
cd legal-metrology-ai

python3 -m venv .venv
source .venv/bin/activate

pip install --upgrade pip
pip install -r requirements.txt

python app.py
```

By default, `app.py` runs on `http://localhost:5001/`.

### Docker Setup

```bash
docker build -t legal-metrology-ai .
docker run -p 7860:7860 -e PORT=7860 legal-metrology-ai
```

The container installs `tesseract-ocr` and starts the app with `gunicorn` (`2` workers, `120s` timeout).

---

## Environment Variables

| Variable | Default | Description |
| --- | --- | --- |
| `PORT` | `5001` (`7860` in Docker) | HTTP port for Flask / Gunicorn |
| `FLASK_DEBUG` | `True` | Enable or disable Flask debug mode (`True`/`False`) |
| `OLLAMA_HOST` | `http://localhost:11434` | Local or remote Ollama server URL |
| `OLLAMA_MODEL` | `qwen2.5vl:7b` | Ollama model name used for RAG synthesis |
| `OLLAMA_TIMEOUT` | `6` | Request timeout in seconds before deterministic fallback |

---

## Demo Accounts

Seeded in `services/db_service.py` for testing role-based scoping:

| Username | Password | Role |
| --- | --- | --- |
| `admin` | `admin123` | Administrator (global view) |
| `inspector` | `inspector123` | Field Inspector (scoped to Insp. Rajesh Kumar) |
| `sharma` | `sharma123` | Field Inspector (scoped to Insp. Anita Sharma) |

Quick-login links and a demo Google SSO route (`/login/google`) are also available on the `/login` page.

---

## Key Routes

- `/` & `/dashboard` — Compliance metrics, charts (`/api/chart-data`), and flagged manufacturers
- `/scan` — Upload package label image for OCR, rule verification, ML risk scoring, and RAG audit
- `/history` — Scan audit history
- `/inspections` & `/violations` — Field inspection logs and statutory violation records
- `/reports` — Combined scan PDF (`/download-report/<scan_id>`) and departmental summary PDF (`/download-department-pdf`)
- `/manufacturers/<mfg_key>` & `/api/manufacturers/risk` — Manufacturer portfolio risk profiles
- `/admin/legal-data` — Legal Knowledge Base rules and Master Product Registry viewer
- `/feedback` — Inspector feedback on rule engine accuracy
- `/api/chat` — Statutory legal assistant endpoint

---

## Regression Testing

Run the compliance engine regression suite:

```bash
python scripts/regression_test.py
```
