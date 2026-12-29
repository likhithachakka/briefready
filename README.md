# BriefReady — Evidence-First AI Client Brief Analyzer

> **“Turn Vague Requests into Clear Project Briefs.”**

Built for **Round 2 of HackTheFuture Hackathon by We Code Coders**  
**Participant:** Chakka Likhitha (Solo) — Project Lead & Full-Stack / AI Integration Developer

---

## 1. The Problem

Freelancers, independent developers, designers, marketers, and small teams regularly receive vague or incomplete project messages such as:

- *“Build a website like Amazon.”*
- *“Create a modern and attractive application.”*
- *“Make it professional and user-friendly.”*
- *“Complete everything as soon as possible.”*

Starting work before resolving these ambiguities leads to scope creep, rework, incorrect assumptions, missed deadlines, and client disagreements.

## 2. How BriefReady Solves It (Evidence-First Differentiator)

Unlike a generic chatbot that rewrites a vague message with invented features, **BriefReady enforces programmatic Evidence-First verification**:

1. **Original Request Preserved Verbatim** — The submitted client text is never rewritten or silently altered.
2. **Confirmed Requirements** — Only claims backed by an **exact verbatim substring quote** stay Confirmed.
3. **Automatic Validator Downgrade** — After Google Gemini returns structured JSON, BriefReady’s Python validator (`backend/app/validator.py`) checks every quote character-for-character against the original input. Any claim whose quote cannot be verified is **automatically downgraded to Unclear Requirements** with an audit note.
4. **Unclear Requirements** — Ambiguous/subjective phrasing (`modern`, `professional`, `like Amazon`, `ASAP`, `viral`) is extracted with why it is unclear and what concrete decision is needed.
5. **Missing Decisions** — Omitted decisions (`target audience`, `budget`, `timeline`, `platform`, `payment gateway`, etc.) remain explicitly marked **`Not mentioned in the original request.`** — never invented.
6. **Consistent Deliverables Checklist** — Separated into **Confirmed Deliverables** and **Deliverables Requiring Clarification**. Unsupported “Confirmed” deliverables are automatically reclassified. Editable, checkable, add/remove, and copyable.
7. **Prioritized Clarification Questions** — Project-specific questions sorted into **High**, **Medium**, and **Low** priority.
8. **9-Section Editable Project Brief** — Ready to review, edit inline, and copy section-by-section or all at once.
9. **Prompt-Injection Defense** — Pasted client messages are wrapped in explicit untrusted-data boundary markers with delimiter escaping and strict system rules.

Supports **10 freelance project categories**: Website Development, Mobile App Development, E-commerce Development, UI/UX Design, Graphic Design, Video Editing, Digital Marketing, Content Creation, SEO Projects, and Automation / No-Code.

---

## 3. Technology Stack

| Layer | Technology | Purpose |
| --- | --- | --- |
| Frontend | React 18, Vite, JavaScript, HTML, CSS, Tailwind CSS, Lucide Icons | Fast, responsive SaaS UI with inline editing & one-click copying |
| Backend | Python 3.12, FastAPI, Uvicorn | Lightweight stateless REST API (`/api/health`, `/api/analyze`) |
| AI Layer | Google Gemini API (`google-genai` SDK) | Structured JSON output with `response_schema` + single repair retry |
| Validation | Pydantic v2 + deterministic Python validator | Schema enforcement, exact-quote checks, consistency enforcement |
| Deployment | Vercel (`frontend/vercel.json`) + Render (`render.yaml`, `backend/Procfile`) | Separate serverless/static frontend & Python API hosting |

No unnecessary database or login system in the Round 2 MVP — client messages are processed statelessly in memory and are not logged or persisted.

---

## 4. Architecture & Folder Structure

```
briefready/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI routes, CORS, input guardrails, safe error handlers
│   │   ├── config.py            # Environment config loader (no hardcoded secrets)
│   │   ├── schemas.py           # Separated Gemini schema vs validated API response schema
│   │   ├── prompts.py           # Evidence-First system prompt + untrusted-input wrapper + repair prompt
│   │   ├── validator.py         # Exact-quote substring checks, downgrade & consistency engine
│   │   └── gemini_service.py    # google-genai SDK integration, single JSON repair retry, typed errors
│   ├── tests/
│   │   ├── test_validator.py    # Unit tests for exact-quote verification & auto-downgrade
│   │   ├── test_api.py          # FastAPI tests for 5 project types & error handling
│   │   └── live_test_samples.py # Standalone live Gemini API runner across 5 categories
│   ├── requirements.txt
│   ├── Procfile
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/          # Modular cards, input form, loading stepper, error banner, copy button
│   │   ├── data/exampleRequests.js  # Curated sample briefs across all 10 freelance types
│   │   ├── services/api.js      # Fetch client with timeout & friendly error mapping
│   │   ├── utils/formatters.js  # Readable plain-text clipboard formatters
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── index.css
│   ├── public/favicon.svg
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   ├── vercel.json
│   └── .env.example
├── docs/
│   ├── BriefReady_Round2_Project_Report.pdf
│   └── generate_report_pdf.py
├── render.yaml
├── .env.example
├── .gitignore
└── README.md
```

### Request Data Flow

```
Freelancer pastes raw brief
   → React Frontend (POST /api/analyze)
   → FastAPI Backend (length checks + untrusted-data boundary wrapper)
   → Google Gemini API (structured JSON schema mode; single repair retry on invalid JSON)
   → Pydantic Schema Validation + Deterministic Exact-Quote Validator
   → Verified BriefAnalysisResponse (with Evidence Integrity score & audit list)
   → React Results Workspace (inline editing, checklist toggles, one-click copying)
```

---

## 5. Local Setup & Installation

### Prerequisites
- Python 3.11+ (3.12 recommended)
- Node.js 18+ (22 recommended)
- A Google Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey)

### Backend Setup

**Mac / Linux:**
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

**Windows (PowerShell):**
```powershell
cd backend
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `backend/.env` and add your real key:

```env
GEMINI_API_KEY=your_actual_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
GEMINI_FALLBACK_MODELS=gemini-3.1-flash-lite,gemini-3.8-flash
ALLOWED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

Start the backend server (run from inside the `backend/` directory):

```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

*(You can add `--reload` during active development; omit it on Windows if Python 3.13 drops a socket with `ERR_EMPTY_RESPONSE`.)*

Verify health: `http://127.0.0.1:8000/api/health`

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` in your browser. (Vite automatically proxies `/api/*` to `http://127.0.0.1:8000` during local development.)

---

## 6. Environment Variables

| Variable | Location | Description |
| --- | --- | --- |
| `GEMINI_API_KEY` | Backend only | **Required** for live analysis. Never exposed to the browser. |
| `GEMINI_MODEL` | Backend only | Defaults to `gemini-3.5-flash-lite` (override if your key uses another model). |
| `GEMINI_FALLBACK_MODELS` | Backend only | Comma-separated fallbacks tried on 503 demand spikes (default `gemini-3.1-flash-lite,gemini-3.8-flash`). |
| `ALLOWED_ORIGINS` | Backend only | Comma-separated CORS origins (add your Vercel domain in production). |
| `MIN_BRIEF_LENGTH` | Backend only | Minimum trimmed input length (default `15`). |
| `MAX_BRIEF_LENGTH` | Backend only | Maximum trimmed input length (default `15000`). |
| `GEMINI_TIMEOUT_SECONDS` | Backend only | API request timeout in seconds (default `45`). |
| `VITE_API_BASE_URL` | Frontend only | Leave empty in local dev; set to Render API URL in Vercel. |

---

## 7. Running Tests

### Automated Unit & API Tests (no API key needed)

```bash
cd backend
source .venv/bin/activate
pytest -v
```

Covers: exact-quote matching, automatic downgrading of fabricated confirmed requirements and client responsibilities, canonical missing-field status enforcement, unsupported deliverable reclassification, priority sorting, prompt-injection delimiter escaping, all 5 project types (mocked Gemini JSON), empty/short/long/malformed input errors, missing API key error, single JSON repair retry, double invalid JSON 502 handling, rate-limit error mapping, and 503 fallback model switching.

### Live Gemini API Tests (verified across all 5 categories)

```bash
cd backend
source .venv/bin/activate
export GEMINI_API_KEY="your_real_key"
python tests/live_test_samples.py
```

Latest live run results (all 5 completed with **100.0% Quote Integrity** and **0 JSON repairs**):

| Category | Model Used | Confirmed | Unclear | Missing | Deliverables | Questions | Integrity |
| --- | --- | --- | --- | --- | --- | --- | --- |
| E-commerce Website | `gemini-3.1-flash-lite` (fallback) | 1 | 3 | 4 | 2 | 3 | 100.0% |
| Mobile App | `gemini-3.5-flash-lite` | 1 | 3 | 5 | 4 | 4 | 100.0% |
| Graphic Design | `gemini-3.5-flash-lite` | 3 | 3 | 7 | 4 | 5 | 100.0% |
| Video Editing | `gemini-3.1-flash-lite` (fallback) | 2 | 2 | 5 | 2 | 3 | 100.0% |
| Digital Marketing | `gemini-3.5-flash-lite` | 1 | 3 | 4 | 1 | 4 | 100.0% |

---

## 8. Deployment

### Backend → Render
1. Push this repo to GitHub.
2. In Render, choose **New → Blueprint** and select this repository (`render.yaml` is pre-configured).
3. Set `GEMINI_API_KEY` and `ALLOWED_ORIGINS` (your Vercel URL) in Render's environment dashboard.
4. Note your live backend URL (e.g. `https://briefready-api.onrender.com`).

### Frontend → Vercel
1. Import this repository in Vercel with **Root Directory** set to `frontend`.
2. Add environment variable `VITE_API_BASE_URL` pointing to your Render backend URL.
3. Deploy — `frontend/vercel.json` handles SPA routing automatically.

---

## 9. Completed Round 2 Features vs Round 3 Proposals

### Implemented in Round 2
- Full React + Tailwind CSS frontend with responsive layout & clean SaaS aesthetic.
- Example Request button cycling through 10 freelance project categories.
- FastAPI backend with `google-genai` structured JSON output (`response_schema`).
- Deterministic Python Evidence-First validator with automatic downgrade & integrity score.
- Single retry JSON repair on malformed model responses.
- Prompt-injection boundary defense & delimiter escaping.
- All 7 mandatory analysis sections (Original Request, Confirmed Requirements/Objectives/Responsibilities, Unclear Requirements, Missing Decisions, Deliverables Checklist, Prioritized Clarification Questions, 9-section Draft Project Brief).
- Full inline editing, interactive checklist checkboxes, custom item add/delete, and one-click copy buttons with feedback toast.
- Comprehensive error handling for empty/short/long input, missing API key, rate limits, timeouts, invalid JSON, and network failures.
- Deployment configs for Vercel and Render + updated Round 2 PDF report.

### Planned Round 3 Improvements (Future Proposals — Not Yet Built)
1. **Smart Requirement Validation** — Detect conflicting requirements and hidden dependencies between requested items.
2. **Client Collaboration** — Share a read-only link for clients to answer clarification questions and approve scope directly.
3. **Project Estimation Assistant** — Generate transparent effort, timeline, and cost ranges derived strictly from confirmed requirements with explicit assumptions and uncertainty bands.

---

## 10. Privacy & Responsible AI

- API keys live exclusively on the backend in environment variables.
- Client requests are processed statelessly in memory and are **not** stored or logged raw.
- All AI-generated briefs are clearly marked as drafts requiring human review before sharing with clients.
