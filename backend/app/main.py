"""FastAPI entry point for BriefReady — Evidence-First AI Client Brief Analyzer.

Stateless MVP: client messages are processed in memory and are NOT persisted
or logged raw.
"""

from __future__ import annotations

import logging
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.gemini_service import BriefReadyServiceError, analyze_with_gemini
from app.schemas import AnalyzeRequest, BriefAnalysisResponse, ErrorResponse
from app.validator import validate_and_enrich_analysis

logger = logging.getLogger("briefready")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

settings = get_settings()

app = FastAPI(
    title="BriefReady API",
    description="Evidence-First AI Client Brief Analyzer powered by Google Gemini and deterministic quote verification.",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Accept"],
)


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    if request.url.path in ("/api/analyze", "/analyze"):
        response.headers["Cache-Control"] = "no-store"
    return response


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_request: Request, _exc: RequestValidationError):
    return JSONResponse(
        status_code=400,
        content=ErrorResponse(
            error="Please provide a valid JSON payload containing the 'client_message' text field.",
            code="INVALID_REQUEST",
        ).model_dump(),
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(_request: Request, exc: Exception):
    # Log type only — never leak raw client message or secrets
    logger.error("Unhandled server error: %s", type(exc).__name__)
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            error="Something went wrong on the server while processing your request. Please try again.",
            code="INTERNAL_ERROR",
        ).model_dump(),
    )


@app.get("/health")
@app.get("/api/health")
def health_check():
    """Lightweight health endpoint reporting service readiness without leaking secrets."""
    current = get_settings()
    return {
        "status": "ok",
        "service": "BriefReady API",
        "version": "2.0.0",
        "gemini_configured": current.is_gemini_configured,
        "model": current.gemini_model,
        "min_brief_length": current.min_brief_length,
        "max_brief_length": current.max_brief_length,
    }


@app.post(
    "/api/analyze",
    response_model=BriefAnalysisResponse,
    responses={
        400: {"model": ErrorResponse},
        429: {"model": ErrorResponse},
        502: {"model": ErrorResponse},
        503: {"model": ErrorResponse},
        504: {"model": ErrorResponse},
    },
)
@app.post("/analyze", response_model=BriefAnalysisResponse, include_in_schema=False)
def analyze_brief(payload: AnalyzeRequest):
    """Analyze a raw client request and return an evidence-verified brief."""
    current = get_settings()
    original_message = payload.client_message
    trimmed = original_message.strip()

    if not trimmed:
        return JSONResponse(
            status_code=400,
            content=ErrorResponse(
                error="Please paste a client project request before clicking Analyze My Brief.",
                code="EMPTY_INPUT",
            ).model_dump(),
        )

    if len(trimmed) < current.min_brief_length:
        return JSONResponse(
            status_code=400,
            content=ErrorResponse(
                error=f"That request is too short to analyze reliably. Please enter at least {current.min_brief_length} characters.",
                code="INPUT_TOO_SHORT",
            ).model_dump(),
        )

    if len(trimmed) > current.max_brief_length:
        return JSONResponse(
            status_code=400,
            content=ErrorResponse(
                error=f"That request is too long ({len(trimmed):,} characters). Please keep it under {current.max_brief_length:,} characters.",
                code="INPUT_TOO_LONG",
            ).model_dump(),
        )

    try:
        raw_analysis, repaired_json, model_used = analyze_with_gemini(trimmed, current)
    except BriefReadyServiceError as exc:
        return JSONResponse(
            status_code=exc.status_code,
            content=ErrorResponse(
                error=exc.message,
                code=exc.code,
            ).model_dump(),
        )

    validated = validate_and_enrich_analysis(
        original_request=original_message,
        raw=raw_analysis,
        model_used=model_used,
        repaired_json=repaired_json,
    )
    return validated
