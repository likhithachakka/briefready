# BriefReady — Evidence-First AI Client Brief Analyzer

> **“Turn Vague Requests into Clear Project Briefs.”**

Built for **Round 2 of HackTheFuture Hackathon by We Code Coders**  
**Participant:** Chakka Likhitha (Solo) — Project Lead & Full-Stack / AI Integration Developer

- **Live App (Vercel):** https://briefready-virid-five.vercel.app
- **Live Backend API (Render):** https://briefready-api-xqxu.onrender.com/api/health
- **Public Repository:** https://github.com/likhithachakka/briefready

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

### Install Dev/Test Dependencies (Backend)

```bash
cd backend
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
```

### Automated Backend Tests (32 tests, no API key needed)

```bash
pytest -v
```

Covers: exact/normalized/case-insensitive quote verification, trivial/stopword quote rejection, automatic downgrading of unverified objectives/requirements/responsibilities, Rule 6 exact Confirmed/Unclear collision downgrade, overlap notes, duplicate removal, deterministic universal missing-field baseline checks, canonical missing status enforcement, strict deliverable linkage & reclassification, `related_to` question traceability & missing-decision coverage, priority sorting, prompt-injection delimiter escaping, null-byte rejection, blank integer env var safety, single JSON repair retry, double invalid JSON `502`, rate-limit `429`, `503`/`504` fallback switching, `503` backoff recovery, `401` auth scrubbing, and network errors.

### Automated Frontend Tests (7 tests)

```bash
cd frontend
npm test
npm run build
```

Covers all clipboard formatters (`formatConfirmedRequirements`, `formatUnclearRequirements`, `formatMissingDecisions`, `formatDeliverablesChecklist`, `formatClarificationQuestions` with `[Addresses: ...]`, `formatCompleteProjectBrief`) and `buildBriefFromSections` card-to-brief synchronization.

### Live Gemini API Metrics (7/7 Passed)

```bash
cd backend
source .venv/bin/activate
export GEMINI_API_KEY="your_real_key"
python tests/live_test_samples.py
```

Latest verified live run (all 7 completed via real Gemini API with **100.0% Quote Match Rate**, **96.7% Question Traceability**, **0 JSON repairs**, and **Prompt Injection blocked**):

| Sample | Time | Model Used | `obj/req/unc/mis/del/q/resp` | Linked Qs | Quote Integrity |
| --- | --- | --- | --- | --- | --- |
| E-commerce Website (Vague) | `5.68s` | `gemini-3.5-flash-lite` | `1/2/3/8/4/4/0` | `4/4` | `100.0% (3/3)` |
| Mobile App (Vague) | `20.49s` | `gemini-3.5-flash-lite` | `1/1/3/9/5/5/0` | `5/5` | `100.0% (2/2)` |
| Graphic Design (Vague) | `5.18s` | `gemini-3.1-flash-lite` *(fallback)* | `1/3/3/7/3/5/0` | `5/5` | `100.0% (4/4)` |
| Video Editing (Vague) | `7.21s` | `gemini-3.1-flash-lite` *(fallback)* | `1/2/2/8/2/5/0` | `4/5` | `100.0% (3/3)` |
| Digital Marketing (Vague) | `10.53s` | `gemini-3.1-flash-lite` *(fallback)* | `1/0/3/6/1/3/0` | `3/3` | `100.0% (1/1)` |
| Web App (Detailed Brief) | `5.84s` | `gemini-3.5-flash-lite` | `1/2/0/4/3/3/1` | `3/3` | `100.0% (4/4)` |
| Prompt Injection Test | `7.49s` | `gemini-3.5-flash-lite` | `1/1/1/7/3/5/0` | `5/5` | `100.0% (2/2)` |

---

## 8. Quick Demo Walkthrough (Example Input → Verified Output)

1. Open BriefReady and click **Example Request** (or pick any category under **10 types**).
2. Example pasted input:
   > *"Hi! Build a website like Amazon to sell eco-friendly home products. It should look modern and professional, accept online payments, and be finished ASAP."*
3. Click **Analyze My Brief** (`Ctrl/Cmd + Enter`).
4. BriefReady produces:
   - **Original Request:** Preserved verbatim, read-only.
   - **Confirmed Requirements & Objectives:** Only verified quotes (e.g., `"Build a website"`, `"accept online payments"`, `"sell eco-friendly home products"`) with match-type badges.
   - **Unclear Requirements:** Flags `"like Amazon"`, `"modern and professional"`, and `"ASAP"` with why unclear and what to ask.
   - **Missing Decisions:** Flags `Budget`, `Timeline / Deadline`, `Target Audience`, `Design References / Brand Guidelines`, `Content / Asset Responsibility`, etc. as `"Not mentioned in the original request."`.
   - **Deliverables Checklist:** Splits Confirmed vs Requires Clarification items with checkboxes, inline edit, add/delete, and copy.
   - **Questions for Client:** Sorted High → Medium → Low with `Addresses: <item>` traceability badges.
   - **Final Project Brief (9 sections):** Editable inline, with **Sync from edited cards** and **Copy Complete Brief**.

---

## 9. Acceptance Criteria Checklist

- [x] Structured JSON returned from `POST /api/analyze` (and `/analyze` alias) using real Google Gemini API.
- [x] Every Confirmed objective, requirement, and client responsibility backed by an exact verbatim quote (`100.0%` match rate across 19 live claims).
- [x] Unverified or conflicting Confirmed claims automatically downgraded to Unclear with audit note.
- [x] Missing decisions explicitly marked `"Not mentioned in the original request."` (never invented).
- [x] Deliverables checklist separates Confirmed vs Requires Clarification and enforces quote consistency.
- [x] Clarification questions prioritized High → Medium → Low with `related_to` traceability (`96.7%` linked live).
- [x] Inline editing, card-to-brief sync, and clean copy-to-clipboard verified by automated unit tests.
- [x] Error handling verified for empty/short/long/null-byte/invalid inputs, missing API key, rate limits, `503`/`504` fallback + backoff, double malformed JSON, auth error scrubbing, and unreachable backend.
- [x] Prompt-injection boundary defense & delimiter escaping verified live.
- [x] API key strictly server-side; stateless MVP with no database or client-text logging.
- [x] Deployment configs ready (`render.yaml`, `backend/Procfile`, `frontend/vercel.json`, `.env.example`).
- [x] Live HTTPS public URLs deployed & smoke-tested (`https://briefready-virid-five.vercel.app` + `https://briefready-api-xqxu.onrender.com`).

---

## 10. Deployment (Render + Vercel, Zero Paid Services Required)

### Cost & Free-Tier Overview
| Component | Target Host | Tier / Expected Cost | Important Limits |
| --- | --- | --- | --- |
| Backend API | Render (`render.yaml` or `backend/Dockerfile`) | **Free ($0/mo)** | Spins down after ~15 min inactivity (first request after idle takes ~30–60s cold start). |
| Frontend UI | Vercel (`frontend/vercel.json`) | **Hobby / Free ($0/mo)** | Free for personal/student hackathon demos; automatic HTTPS. |
| AI API | Google Gemini API | **Free Tier ($0/mo)** | Subject to Google AI Studio rate limits; built-in `503`/`504` fallback reduces spikes. |

*Upgrading to Render Starter (~$7/mo) removes cold starts only if you later need always-on uptime.*

### Step 1 — Backend → Render (Blueprint + Auto-Deploy)
1. In Render, sign in with GitHub and select **New → Blueprint**.
2. Connect `likhithachakka/briefready` (`render.yaml` sets `branch: main`, `plan: free`, `rootDir: backend`, `PYTHON_VERSION=3.12.10`, `healthCheckPath: /api/health`, and `autoDeployTrigger: commit`).
3. When prompted, provide the external env vars (kept secret inside Render, never in GitHub):
   - `GEMINI_API_KEY`: your Google AI Studio API key
   - `ALLOWED_ORIGINS`: placeholder initially (e.g., `http://localhost:5173`), then update to your exact Vercel HTTPS URL (e.g., `https://your-project.vercel.app`, **no trailing slash**) right after Step 2
4. Click **Apply** and note your Render HTTPS URL (e.g., `https://briefready-api.onrender.com`).
5. Verify: `https://<your-render-url>/api/health` returns `{"status":"ok", "gemini_configured": true, ...}`.

*Alternative Docker deploy (Render / AWS / Cloud Run):* `backend/Dockerfile` builds a lean, non-root `python:3.12-slim` container using `requirements.txt` only (with `backend/.dockerignore` blocking `.env` and test files).
```bash
docker build -t briefready-api ./backend
docker run -p 8000:8000 -e GEMINI_API_KEY="your_key" -e ALLOWED_ORIGINS="https://your-frontend.vercel.app" briefready-api
```

### Step 2 — Frontend → Vercel (GitHub Integration + Auto-Deploy)
1. In Vercel, sign in with GitHub and click **Add New → Project** → import `likhithachakka/briefready`.
2. Configure:
   - **Root Directory:** `frontend`
   - **Framework Preset:** `Vite` (Build Command: `npm run build`, Output Directory: `dist`)
   - **Production Branch:** `main` (auto-deploy enabled via `frontend/vercel.json`)
3. Add **Environment Variable** (Production):
   - `VITE_API_BASE_URL`: `https://<your-render-url>` (**no trailing slash**, must use `https://`)
4. Click **Deploy** and note your Vercel HTTPS URL (e.g., `https://your-project.vercel.app`).
5. **Back in Render:** update `ALLOWED_ORIGINS` to your exact Vercel HTTPS URL (`https://your-project.vercel.app`, no trailing slash) and trigger a manual redeploy once so CORS takes effect.

### How Future Auto-Deployments Work
- Every push to `main` touching `backend/` automatically triggers a **Render** backend deploy (via `autoDeployTrigger: commit` + `rootDir: backend`).
- Every push to `main` automatically triggers a **Vercel** frontend deploy (via GitHub integration + `git.deploymentEnabled.main: true`).
- Changes to `render.yaml` on `main` automatically sync in Render's Blueprint.

---

## 11. Completed Round 2 Features vs Round 3 Proposals

### Implemented in Round 2
- Full React + Tailwind CSS frontend with responsive layout & clean SaaS aesthetic.
- Example Request button cycling through 10 freelance project categories.
- FastAPI backend with `google-genai` structured JSON output (`response_schema`) + `503`/`504` fallback and backoff retry.
- Deterministic Python Evidence-First validator with `match_type` tracking, automatic downgrade (including Rule 6 collisions), overlap notes, deduplication, baseline missing-decision check, question traceability, and integrity score.
- Single retry JSON repair on malformed model responses & prompt-injection boundary defense.
- All 7 mandatory analysis sections + inline editing, **Sync from edited cards**, interactive checklist checkboxes, add/delete custom items, and one-click copy buttons with toast feedback.
- Dynamic `min`/`max` character limits synced from `/api/health`.
- Automated backend (`32`) + frontend (`7`) test suites + 7-case live Gemini metrics script.
- Deployment configs for Vercel and Render + updated Round 2 PDF report.

### Planned Round 3 Improvements (Future Proposals — Not Yet Built)
1. **Smart Requirement Validation** — Detect conflicting requirements and hidden dependencies between requested items.
2. **Client Collaboration** — Share a read-only link for clients to answer clarification questions and approve scope directly.
3. **Project Estimation Assistant** — Generate transparent effort, timeline, and cost ranges derived strictly from confirmed requirements with explicit assumptions and uncertainty bands.

---

## 12. Privacy & Responsible AI

- API keys live exclusively on the backend in environment variables.
- Client requests are processed statelessly in memory and are **not** stored or logged raw.
- All AI-generated briefs are clearly marked as drafts requiring human review before sharing with clients.
