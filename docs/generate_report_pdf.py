"""Generate BriefReady Round 2 Project Report PDF using ReportLab."""

from __future__ import annotations

import os
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

NAVY = colors.HexColor("#0F172A")
BLUE = colors.HexColor("#1E40AF")
BLUE_SOFT = colors.HexColor("#EFF6FF")
SLATE = colors.HexColor("#475569")
LIGHT_BG = colors.HexColor("#F8FAFC")
BORDER = colors.HexColor("#CBD5E1")
EMERALD_BG = colors.HexColor("#ECFDF5")
EMERALD_TEXT = colors.HexColor("#065F46")
AMBER_BG = colors.HexColor("#FFFBEB")
AMBER_TEXT = colors.HexColor("#92400E")
ROSE_BG = colors.HexColor("#FFF1F2")
ROSE_TEXT = colors.HexColor("#9F1239")


def add_header_footer(canvas, doc):
    canvas.saveState()
    w, h = A4
    if doc.page > 1:
        canvas.setStrokeColor(BORDER)
        canvas.setLineWidth(0.5)
        canvas.line(18 * mm, h - 14 * mm, w - 18 * mm, h - 14 * mm)
        canvas.setFont("Helvetica-Bold", 8)
        canvas.setFillColor(BLUE)
        canvas.drawString(18 * mm, h - 11.5 * mm, "BRIEFREADY")
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(SLATE)
        canvas.drawRightString(w - 18 * mm, h - 11.5 * mm, "HackTheFuture Round 2 — Project Report")
    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.5)
    canvas.line(18 * mm, 13 * mm, w - 18 * mm, 13 * mm)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(SLATE)
    canvas.drawString(18 * mm, 8.5 * mm, "BriefReady  |  Evidence-First AI Client Brief Analyzer")
    canvas.drawRightString(w - 18 * mm, 8.5 * mm, f"Page {doc.page}")
    canvas.restoreState()


def build_pdf(output_path: str) -> None:
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=20 * mm,
        bottomMargin=19 * mm,
        title="BriefReady — Round 2 Project Report",
        author="Chakka Likhitha",
    )

    styles = getSampleStyleSheet()
    body = ParagraphStyle(
        "BRBody",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9.4,
        leading=13.6,
        textColor=NAVY,
        spaceAfter=5,
    )
    bullet = ParagraphStyle(
        "BRBullet",
        parent=body,
        leftIndent=12,
        firstLineIndent=-8,
        spaceAfter=3.2,
    )
    h1 = ParagraphStyle(
        "BRH1",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=13,
        leading=16.5,
        textColor=NAVY,
        spaceBefore=8,
        spaceAfter=4,
    )
    h2 = ParagraphStyle(
        "BRH2",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=10.5,
        leading=14,
        textColor=BLUE,
        spaceBefore=6,
        spaceAfter=3,
    )
    tbl_text = ParagraphStyle(
        "BRTbl",
        parent=body,
        fontSize=8.0,
        leading=10.8,
        spaceAfter=0,
    )
    tbl_head = ParagraphStyle(
        "BRTblHead",
        parent=tbl_text,
        fontName="Helvetica-Bold",
        textColor=colors.white,
    )

    def make_table(rows, col_widths):
        t = Table(rows, colWidths=col_widths, repeatRows=1)
        t.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("GRID", (0, 0), (-1, -1), 0.45, BORDER),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
                    ("LEFTPADDING", (0, 0), (-1, -1), 5.5),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 5.5),
                    ("TOPPADDING", (0, 0), (-1, -1), 2.8),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 2.8),
                ]
            )
        )
        return t

    story = []

    # Cover Banner
    banner = Table(
        [
            [
                Paragraph(
                    "<font color='#93C5FD' size='8.5'><b>HACKTHEFUTURE HACKATHON  •  WE CODE CODERS  •  ROUND 2 SUBMISSION</b></font><br/><br/>"
                    "<font color='white' size='24'><b>BriefReady</b></font><br/>"
                    "<font color='#E2E8F0' size='12'>Evidence-First AI Client Brief Analyzer</font><br/><br/>"
                    "<font color='#BFDBFE' size='10'><i>“Turn Vague Requests into Clear Project Briefs.”</i></font>",
                    ParagraphStyle("BannerText", fontName="Helvetica", leading=15),
                )
            ]
        ],
        colWidths=[174 * mm],
    )
    banner.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), NAVY),
                ("LEFTPADDING", (0, 0), (-1, -1), 16),
                ("RIGHTPADDING", (0, 0), (-1, -1), 16),
                ("TOPPADDING", (0, 0), (-1, -1), 22),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 22),
                ("LINEBELOW", (0, 0), (-1, -1), 4, BLUE),
            ]
        )
    )
    story.append(banner)
    story.append(Spacer(1, 8))

    meta = make_table(
        [
            [Paragraph("Field", tbl_head), Paragraph("Details", tbl_head)],
            [Paragraph("<b>Product Name</b>", tbl_text), Paragraph("BriefReady — Evidence-First AI Client Brief Analyzer", tbl_text)],
            [Paragraph("<b>Team / Participant</b>", tbl_text), Paragraph("Chakka Likhitha (Solo Participant)", tbl_text)],
            [Paragraph("<b>Contact Email</b>", tbl_text), Paragraph("likhithachakka3@gmail.com", tbl_text)],
            [Paragraph("<b>Live App (Vercel)</b>", tbl_text), Paragraph("https://briefready-virid-five.vercel.app", tbl_text)],
            [Paragraph("<b>Live Backend (Render)</b>", tbl_text), Paragraph("https://briefready-api-xqxu.onrender.com/api/health", tbl_text)],
            [Paragraph("<b>GitHub Repo (Public)</b>", tbl_text), Paragraph("https://github.com/likhithachakka/briefready", tbl_text)],
            [Paragraph("<b>Round Status</b>", tbl_text), Paragraph("Round 2 Live MVP (React + FastAPI + Gemini API + Pydantic Validator)", tbl_text)],
        ],
        [48 * mm, 126 * mm],
    )
    story.append(meta)
    story.append(Spacer(1, 6))

    # 1. Problem Statement
    story.append(Paragraph("1. Problem Statement", h1))
    story.append(
        Paragraph(
            "Freelancers, independent developers, designers, and small agencies routinely receive vague or incomplete client messages "
            "over email and chat—such as <i>“Build a website like Amazon,” “Create a modern and attractive app,” “Make it professional "
            "and user-friendly,”</i> or <i>“Finish everything ASAP.”</i> When teams start executing without clarifying those gaps, "
            "misunderstandings quickly become scope creep, unexpected rework, missed deadlines, inaccurate estimates, and client disputes.",
            body,
        )
    )
    callout = Table(
        [
            [
                Paragraph(
                    "<b>Core Insight:</b> The problem is not merely formatting a project document—it is rigorously separating "
                    "<b>what the client actually stated</b>, <b>what is ambiguous</b>, and <b>what has not been decided yet</b>.",
                    ParagraphStyle("Callout", parent=body, textColor=BLUE, spaceAfter=0),
                )
            ]
        ],
        colWidths=[174 * mm],
    )
    callout.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), BLUE_SOFT),
                ("LINEBEFORE", (0, 0), (0, -1), 3, BLUE),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    story.append(callout)

    # 2. Target Users
    story.append(Paragraph("2. Target Users & Supported Project Types", h1))
    story.append(
        Paragraph(
            "BriefReady is intentionally domain-agnostic rather than limited to web development. Both the AI system instructions "
            "and the built-in Example Request picker support ten freelance project categories:",
            body,
        )
    )
    cats = [
        [Paragraph("1. Website Development", tbl_text), Paragraph("6. Video Editing", tbl_text)],
        [Paragraph("2. Mobile Application Development", tbl_text), Paragraph("7. Digital Marketing", tbl_text)],
        [Paragraph("3. E-commerce Development", tbl_text), Paragraph("8. Content Creation", tbl_text)],
        [Paragraph("4. UI/UX Design", tbl_text), Paragraph("9. SEO Projects", tbl_text)],
        [Paragraph("5. Graphic Design", tbl_text), Paragraph("10. Automation & No-Code Projects", tbl_text)],
    ]
    cat_tbl = Table(cats, colWidths=[87 * mm, 87 * mm])
    cat_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BG),
                ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    story.append(cat_tbl)

    # 3. Proposed Solution
    story.append(PageBreak())
    story.append(Paragraph("3. Proposed Solution & Evidence-First Differentiator", h1))
    story.append(
        Paragraph(
            "Unlike a generic chatbot that guesses features and rewrites vague requests confidently, BriefReady enforces "
            "<b>evidence-based classification backed by deterministic Python verification</b>:",
            body,
        )
    )
    tax = Table(
        [
            [Paragraph("Category", tbl_head), Paragraph("Definition", tbl_head), Paragraph("Enforcement Guarantee", tbl_head)],
            [
                Paragraph("<b>CONFIRMED</b>", ParagraphStyle("C", parent=tbl_text, textColor=EMERALD_TEXT)),
                Paragraph("Explicitly stated in the original client wording.", tbl_text),
                Paragraph("Requires a verbatim substring quote verified in Python. Unverified AI claims are auto-downgraded to Unclear.", tbl_text),
            ],
            [
                Paragraph("<b>UNCLEAR</b>", ParagraphStyle("U", parent=tbl_text, textColor=AMBER_TEXT)),
                Paragraph("Mentioned, but vague, subjective, or open to interpretation (e.g., “modern”, “ASAP”, “like Amazon”).", tbl_text),
                Paragraph("Shows original quote, why it is unclear, what needs clarification, plus a badge if downgraded by validator.", tbl_text),
            ],
            [
                Paragraph("<b>MISSING</b>", ParagraphStyle("M", parent=tbl_text, textColor=ROSE_TEXT)),
                Paragraph("Critical decisions omitted from the request (audience, platform, budget, timeline, formats, KPIs).", tbl_text),
                Paragraph("Validator enforces exact status: “Not mentioned in the original request.” Never invented as a requirement.", tbl_text),
            ],
        ],
        colWidths=[32 * mm, 64 * mm, 78 * mm],
        repeatRows=1,
    )
    tax.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("BACKGROUND", (0, 1), (0, 1), EMERALD_BG),
                ("BACKGROUND", (0, 2), (0, 2), AMBER_BG),
                ("BACKGROUND", (0, 3), (0, 3), ROSE_BG),
                ("GRID", (0, 0), (-1, -1), 0.45, BORDER),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    story.append(tax)

    # 4. Core Workflow
    story.append(Paragraph("4. End-to-End Core Workflow", h1))
    wf_steps = [
        ("1. Paste Input:", "Freelancer opens BriefReady and pastes a raw client message (or clicks Example Request to try 10 project types)."),
        ("2. Submit:", "User clicks “Analyze My Brief” (or presses Ctrl/Cmd + Enter). Frontend validates length and displays a multi-step loading state."),
        ("3. API Guardrails:", "FastAPI checks empty/short/long bounds, wraps input in untrusted-data boundary markers, and escapes delimiter spoofing."),
        ("4. Gemini Structured Analysis:", "Backend calls Google Gemini via the official google-genai SDK with response_schema=GeminiBriefAnalysis and JSON mode (with 1 repair retry if parsing fails)."),
        ("5. Deterministic Validation:", "validator.py verifies exact quotes, downgrades unverified confirmed items/responsibilities, enforces canonical missing statuses, reclassifies unsupported deliverables, and computes an Evidence Integrity Score."),
        ("6. Review & Edit:", "Frontend renders 7 distinct cards (Original Request, Confirmed, Unclear, Missing, Deliverables Checklist, Questions, 9-Section Brief) with inline editing."),
        ("7. Copy & Share:", "User copies individual sections, the Deliverables Checklist, or the Complete Project Brief with instant toast feedback."),
    ]
    for title, desc in wf_steps:
        story.append(Paragraph(f"• <b>{title}</b> {desc}", bullet))

    story.append(Paragraph("5. Key Implementation Highlights", h1))
    story.append(Paragraph("• <b>Two-Schema Separation:</b> <code>GeminiBriefAnalysis</code> defines only fields Gemini should generate, while <code>BriefAnalysisResponse</code> adds server-computed fields (<code>original_request</code>, <code>evidence_verified</code>, <code>downgraded_from_confirmed</code>, <code>verification_summary</code>). The model can never forge its own verification score.", bullet))
    story.append(Paragraph("• <b>Single Repair Retry:</b> If Gemini ever returns malformed or schema-invalid JSON (even inside markdown fences), <code>gemini_service.py</code> strips fences and retries exactly once with a concise repair instruction before safely returning HTTP 502.", bullet))
    story.append(Paragraph("• <b>Prompt-Injection Defense:</b> Untrusted client messages are wrapped in <code>&lt;&lt;&lt;CLIENT_REQUEST_START&gt;&gt;&gt;</code> / <code>&lt;&lt;&lt;CLIENT_REQUEST_END&gt;&gt;&gt;</code> markers and any spoofed markers inside the user input are escaped in both analysis and repair prompts.", bullet))
    story.append(Paragraph("• <b>Zero Secret Exposure:</b> <code>GEMINI_API_KEY</code> is loaded only via backend environment variables (<code>backend/.env</code> locally, host secrets in production) and never returned in <code>/api/health</code> or frontend bundles.", bullet))

    story.append(PageBreak())

    # 6. Completed Features
    story.append(Paragraph("6. Completed Round 2 Features (Implemented & Verified)", h1))
    feat_rows = [
        [Paragraph("Area", tbl_head), Paragraph("Implemented Capability", tbl_head), Paragraph("Verification Status", tbl_head)],
        [Paragraph("Frontend UI", tbl_text), Paragraph("Clean SaaS interface with BriefReady branding, tagline, sticky header, status badge, responsive cards, and jump navigation.", tbl_text), Paragraph("Built & tested in browser", tbl_text)],
        [Paragraph("10-Category Examples", tbl_text), Paragraph("Example Request button cycles realistic vague briefs; collapsible picker exposes all 10 freelance categories.", tbl_text), Paragraph("Built & tested in browser", tbl_text)],
        [Paragraph("Original Request Card", tbl_text), Paragraph("Displays verbatim submitted text read-only with copy button; never echoed from LLM output.", tbl_text), Paragraph("Unit & API tested", tbl_text)],
        [Paragraph("Evidence-First Validator", tbl_text), Paragraph("Exact substring check, automatic Confirmed→Unclear downgrade, canonical missing status, deliverable reclassification, integrity score.", tbl_text), Paragraph("Unit & API tested", tbl_text)],
        [Paragraph("Deliverables Checklist", tbl_text), Paragraph("Separates Confirmed vs Requires Clarification items; interactive checkboxes, inline edit, add/delete, copy formatted checklist.", tbl_text), Paragraph("Built & unit-tested", tbl_text)],
        [Paragraph("Clarification Questions", tbl_text), Paragraph("Sorted High → Medium → Low priority with rationale, inline editing, and copy button.", tbl_text), Paragraph("Unit & API tested", tbl_text)],
        [Paragraph("9-Section Draft Brief", tbl_text), Paragraph("Editable Overview, Objectives, Confirmed, Unclear, Missing, Deliverables, Client Responsibilities, Pending Clarifications, Scope Limitations.", tbl_text), Paragraph("Built & unit-tested", tbl_text)],
        [Paragraph("AI Integration & Safety", tbl_text), Paragraph("google-genai SDK structured JSON output, automatic 503 fallback, single repair retry, untrusted-input delimiter defense, secret kept server-side.", tbl_text), Paragraph("Live & unit tested", tbl_text)],
        [Paragraph("Error Handling", tbl_text), Paragraph("Friendly messages for empty/short/long input, invalid payload, missing API key (503), rate limits (429), timeouts (504), invalid JSON (502), network errors.", tbl_text), Paragraph("API & curl tested", tbl_text)],
        [Paragraph("Live Deployment", tbl_text), Paragraph("Deployed over HTTPS with auto-deploy from GitHub main: Vercel frontend (briefready-virid-five.vercel.app) + Render backend (briefready-api-xqxu.onrender.com), strict CORS allowlist, security headers, and non-root Dockerfile.", tbl_text), Paragraph("Live & smoke-tested", tbl_text)],
    ]
    story.append(make_table(feat_rows, [34 * mm, 102 * mm, 38 * mm]))

    # 7. Technology Stack
    story.append(Paragraph("7. Technology Stack & Architecture", h1))
    stack_rows = [
        [Paragraph("Layer", tbl_head), Paragraph("Technology", tbl_head), Paragraph("Rationale", tbl_head)],
        [Paragraph("Frontend", tbl_text), Paragraph("React 18, Vite 5, JavaScript, HTML, CSS, Tailwind CSS 3, Lucide Icons", tbl_text), Paragraph("Component-driven, fast builds, accessible responsive UI, easy for a solo student developer to maintain.", tbl_text)],
        [Paragraph("Backend API", tbl_text), Paragraph("Python 3.12, FastAPI, Uvicorn", tbl_text), Paragraph("Lightweight REST API with automatic OpenAPI docs and clean async/sync ergonomics.", tbl_text)],
        [Paragraph("AI Layer", tbl_text), Paragraph("Google Gemini API (google-genai SDK, gemini-3.5-flash-lite + fallbacks)", tbl_text), Paragraph("Fast structured JSON schema output with automatic 503/504 fallback resilience.", tbl_text)],
        [Paragraph("Validation", tbl_text), Paragraph("Pydantic v2 + custom validator.py", tbl_text), Paragraph("Strict type validation plus deterministic quote verification against original input.", tbl_text)],
        [Paragraph("Storage", tbl_text), Paragraph("Stateless (in-memory only)", tbl_text), Paragraph("No unnecessary database or auth complexity; protects client privacy by not retaining briefs.", tbl_text)],
        [Paragraph("Deployment", tbl_text), Paragraph("Vercel (frontend) + Render (backend)", tbl_text), Paragraph("Simple separated hosting with HTTPS and server-side environment secrets.", tbl_text)],
    ]
    story.append(make_table(stack_rows, [28 * mm, 64 * mm, 82 * mm]))

    story.append(PageBreak())

    # 8. Testing & Verification Transparency
    story.append(Paragraph("8. Testing & Verification Status", h1))
    story.append(
        Paragraph(
            "All automated backend (<b>32/32</b>), frontend (<b>7/7</b>), production build, Docker image build, and <b>7 live Google Gemini API tests</b> "
            "(5 vague categories + detailed brief + prompt-injection test) passed with <b>100.0% exact-quote match rate (19/19)</b>, "
            "<b>96.7% question traceability (29/30)</b>, zero JSON repairs, and automatic 503 fallback resilience.",
            body,
        )
    )
    test_rows = [
        [Paragraph("Suite", tbl_head), Paragraph("Coverage", tbl_head), Paragraph("Result", tbl_head)],
        [Paragraph("backend/tests/test_validator.py", tbl_text), Paragraph("Exact/normalized/case quote checks, stopword rejection, downgrades, Rule 6 collision, overlap notes, dedup, missing baseline, strict deliverables, question traceability.", tbl_text), Paragraph("8/8 Passed", tbl_text)],
        [Paragraph("backend/tests/test_api.py", tbl_text), Paragraph("5 categories, bounds, null-byte check, missing key (503), delimiter escaping, JSON repair, 502/429/503/504 fallback + backoff, auth scrubbing, security headers, env safety.", tbl_text), Paragraph("24/24 Passed", tbl_text)],
        [Paragraph("frontend (node --test & build)", tbl_text), Paragraph("7 unit tests for copy formatters, related_to tags, checklist marks & card-to-brief sync; Vite production build.", tbl_text), Paragraph("7/7 & Built (2.12s)", tbl_text)],
        [Paragraph("Live Gemini API (7 Briefs)", tbl_text), Paragraph("5 vague categories + detailed brief + prompt injection — 100.0% quote match (19/19), 96.7% linked Qs (29/30), 0 repairs, injection blocked.", tbl_text), Paragraph("7/7 Passed", tbl_text)],
        [Paragraph("Live HTTPS Smoke Tests", tbl_text), Paragraph("Vercel HTTP 200 + headers, Render /api/health 200, CORS allow/block preflight, INPUT_TOO_SHORT 400, live POST /api/analyze (100% integrity, 4/4 exact), AI Ready badge.", tbl_text), Paragraph("All Passed", tbl_text)],
    ]
    story.append(make_table(test_rows, [48 * mm, 94 * mm, 32 * mm]))

    # 9. Changes from Round 1
    story.append(Paragraph("9. Changes from Round 1 Plan", h1))
    chg_rows = [
        [Paragraph("Item", tbl_head), Paragraph("Round 1 Plan", tbl_head), Paragraph("Round 2 Implementation & Rationale", tbl_head)],
        [Paragraph("Default Gemini Model", tbl_text), Paragraph("Model availability to be checked during build.", tbl_text), Paragraph("Defaulted to live-verified gemini-3.5-flash-lite with automatic 503 fallback (gemini-3.1-flash-lite, gemini-3.8-flash) after testing revealed retired 2.5 models and demand spikes.", tbl_text)],
        [Paragraph("Evidence Integrity Audit", tbl_text), Paragraph("Conceptual exact-quote validation.", tbl_text), Paragraph("Upgraded to a full deterministic Python validator computing a quote integrity score, auto-downgrading unverified claims, and showing an expandable audit trail.", tbl_text)],
        [Paragraph("Prompt-Injection Defense", tbl_text), Paragraph("Not explicitly detailed in Round 1.", tbl_text), Paragraph("Added explicit boundary markers, delimiter escaping in both initial and repair prompts, and untrusted-input system instructions.", tbl_text)],
        [Paragraph("Multi-Discipline Examples", tbl_text), Paragraph("Focused mainly on web/e-commerce examples.", tbl_text), Paragraph("Expanded Example Request selector to cover all 10 freelance project types.", tbl_text)],
        [Paragraph("Checklist Interactivity", tbl_text), Paragraph("Simple read/copy checklist.", tbl_text), Paragraph("Separated Confirmed vs Requires Clarification items with checkboxes, inline editing, add/delete custom items, and formatted Markdown-style copy.", tbl_text)],
        [Paragraph("Secondary Email Draft", tbl_text), Paragraph("Optional Round 1 secondary feature.", tbl_text), Paragraph("Deferred to keep Round 2 tightly focused on the core analysis → edit → copy workflow without bloating the UI.", tbl_text)],
    ]
    story.append(make_table(chg_rows, [36 * mm, 48 * mm, 90 * mm]))

    # 10. Round 3 Improvements (Proposals Only)
    story.append(Paragraph("10. Proposed Round 3 Improvements (Future Roadmap)", h1))
    story.append(
        Paragraph(
            "<i>Note: The following three features are future Round 3 proposals and are <b>not</b> claimed as completed Round 2 functionality.</i>",
            body,
        )
    )
    r3_rows = [
        [Paragraph("Proposal", tbl_head), Paragraph("Problem Addressed & Planned Capability", tbl_head)],
        [
            Paragraph("<b>1. Smart Requirement Validation</b>", tbl_text),
            Paragraph("Detect conflicting requirements (e.g., “build like Amazon” + “launch in 3 days on a minimal budget”) and surface hidden dependencies between requested features before kickoff.", tbl_text),
        ],
        [
            Paragraph("<b>2. Client Collaboration</b>", tbl_text),
            Paragraph("Allow freelancers to share a structured brief link with clients so clients can answer clarification questions, comment on ambiguous phrases, and approve the final scope directly.", tbl_text),
        ],
        [
            Paragraph("<b>3. Project Estimation Assistant</b>", tbl_text),
            Paragraph("Estimate effort, milestone timelines, and cost ranges derived strictly from confirmed requirements, explicitly documenting every assumption and uncertainty band.", tbl_text),
        ],
    ]
    story.append(make_table(r3_rows, [54 * mm, 120 * mm]))

    story.append(Spacer(1, 8))
    story.append(HRFlowable(width="100%", thickness=0.6, color=BORDER))
    story.append(Spacer(1, 4))
    story.append(
        Paragraph(
            "<b>Summary:</b> BriefReady turns Round 1’s concept into a clean, well-tested, live deployed Round 2 MVP where judges can "
            "independently inspect how evidence-first AI prevents hallucinations and helps freelancers turn vague requests into clear, actionable briefs.",
            ParagraphStyle("FooterNote", parent=body, textColor=SLATE),
        )
    )

    doc.build(story, onFirstPage=add_header_footer, onLaterPages=add_header_footer)
    print(f"Generated PDF: {output_path}")


if __name__ == "__main__":
    out = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "BriefReady_Round2_Project_Report.pdf",
    )
    build_pdf(out)
