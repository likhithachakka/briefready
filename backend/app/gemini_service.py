"""Google Gemini API integration service for BriefReady.

Features:
- Uses the official `google-genai` SDK with structured JSON output mode.
- Enforces Pydantic validation on model responses.
- Retries once with a targeted JSON repair prompt if parsing/validation fails.
- Converts provider/network failures into clean typed exceptions (no raw
  stack traces or API keys leaked to callers).
"""

from __future__ import annotations

import json
import re
import time
from typing import Tuple

from pydantic import ValidationError

from app.config import Settings
from app.prompts import SYSTEM_INSTRUCTION, build_repair_prompt, build_user_prompt
from app.schemas import GeminiBriefAnalysis

TRANSIENT_503_BACKOFF_SECONDS = 0.8


class BriefReadyServiceError(Exception):
    """Base application error carrying a safe user-facing message and HTTP code."""

    def __init__(self, message: str, code: str, status_code: int = 500):
        super().__init__(message)
        self.message = message
        self.code = code
        self.status_code = status_code


def _extract_json_text(raw_text: str) -> str:
    """Strip optional markdown code fences if a model wraps JSON in ```json."""
    text = (raw_text or "").strip()
    fence_match = re.search(r"```(?:json)?\s*(.*?)```", text, flags=re.DOTALL | re.IGNORECASE)
    if fence_match:
        return fence_match.group(1).strip()
    return text


def _parse_analysis_json(raw_text: str) -> GeminiBriefAnalysis:
    cleaned = _extract_json_text(raw_text)
    if not cleaned:
        raise ValueError("Empty response received from AI model.")
    data = json.loads(cleaned)
    return GeminiBriefAnalysis.model_validate(data)


def _is_transient_capacity_error(exc: Exception) -> bool:
    msg = str(exc).lower()
    return any(
        tok in msg
        for tok in ("503", "unavailable", "high demand", "overloaded", "try again later")
    )


def _is_timeout_error(exc: Exception) -> bool:
    msg = str(exc).lower()
    return any(
        tok in msg
        for tok in ("504", "timeout", "timed out", "deadline", "deadline_exceeded")
    )


def _map_sdk_exception(exc: Exception) -> BriefReadyServiceError:
    """Translate Gemini SDK exceptions into safe, understandable errors."""
    msg = str(exc).lower()
    if any(tok in msg for tok in ("429", "quota", "rate limit", "resource_exhausted")):
        return BriefReadyServiceError(
            "The AI service is temporarily rate-limited or out of quota. Please wait a moment and try again.",
            code="RATE_LIMITED",
            status_code=429,
        )
    if any(tok in msg for tok in ("401", "403", "api key", "api_key_invalid", "permission_denied", "unauthenticated")):
        return BriefReadyServiceError(
            "The configured Gemini API key appears invalid or lacks permission. Please verify GEMINI_API_KEY on the backend.",
            code="API_AUTH_ERROR",
            status_code=502,
        )
    if _is_transient_capacity_error(exc):
        return BriefReadyServiceError(
            "The AI model is temporarily experiencing high demand. Please try again in a few moments.",
            code="AI_UNAVAILABLE",
            status_code=503,
        )
    if _is_timeout_error(exc):
        return BriefReadyServiceError(
            "The AI analysis timed out. Please try again or shorten very long client messages.",
            code="AI_TIMEOUT",
            status_code=504,
        )
    if any(tok in msg for tok in ("not found", "404", "is not supported")):
        return BriefReadyServiceError(
            "The configured Gemini model could not be accessed. Check GEMINI_MODEL in your backend environment.",
            code="MODEL_NOT_FOUND",
            status_code=502,
        )
    if any(tok in msg for tok in ("connection", "network", "dns", "refused", "reset")):
        return BriefReadyServiceError(
            "Could not reach the Gemini API due to a network error. Please try again shortly.",
            code="NETWORK_ERROR",
            status_code=502,
        )
    return BriefReadyServiceError(
        "The AI service encountered an unexpected error while analyzing the brief. Please try again.",
        code="AI_SERVICE_ERROR",
        status_code=502,
    )


def _generate_with_fallback(client, candidates: list[str], prompt: str, config):
    """Try candidate Gemini models, falling back on transient 503/504 errors.

    If every candidate returns a transient 503 capacity error on the first pass,
    waits briefly once and retries the primary fast candidate to absorb short spikes.
    """
    last_exc: Exception | None = None
    saw_only_503 = True

    for candidate in candidates:
        try:
            response = client.models.generate_content(
                model=candidate,
                contents=prompt,
                config=config,
            )
            return response, candidate
        except Exception as exc:
            last_exc = exc
            if _is_transient_capacity_error(exc):
                continue
            if _is_timeout_error(exc):
                saw_only_503 = False
                continue
            raise _map_sdk_exception(exc) from exc

    if saw_only_503 and candidates and last_exc is not None:
        time.sleep(TRANSIENT_503_BACKOFF_SECONDS)
        try:
            response = client.models.generate_content(
                model=candidates[0],
                contents=prompt,
                config=config,
            )
            return response, candidates[0]
        except Exception as exc:
            last_exc = exc

    raise _map_sdk_exception(last_exc or RuntimeError("AI service unavailable"))


def analyze_with_gemini(
    client_message: str,
    settings: Settings,
) -> Tuple[GeminiBriefAnalysis, bool, str]:
    """Call Google Gemini to produce a validated `GeminiBriefAnalysis`.

    Returns:
        Tuple of (parsed_analysis, repaired_json_flag, model_used).
    """
    if not settings.is_gemini_configured:
        raise BriefReadyServiceError(
            "Gemini API key is not configured on the backend. Add GEMINI_API_KEY to backend/.env (or your host environment variables) and restart the server.",
            code="MISSING_API_KEY",
            status_code=503,
        )

    try:
        from google import genai
        from google.genai import types
    except ImportError as exc:
        raise BriefReadyServiceError(
            "The Google GenAI SDK is not installed on the backend. Run `pip install -r requirements.txt`.",
            code="SDK_MISSING",
            status_code=500,
        ) from exc

    client = genai.Client(api_key=settings.gemini_api_key)

    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_INSTRUCTION,
        temperature=0.1,
        response_mime_type="application/json",
        response_schema=GeminiBriefAnalysis,
        http_options=types.HttpOptions(timeout=settings.gemini_timeout_seconds * 1000),
    )

    user_prompt = build_user_prompt(client_message)

    candidates = [settings.gemini_model] + [
        m for m in settings.gemini_fallback_models if m != settings.gemini_model
    ]

    response, model_used = _generate_with_fallback(client, candidates, user_prompt, config)
    raw_text = getattr(response, "text", None) or ""

    try:
        return _parse_analysis_json(raw_text), False, model_used
    except (json.JSONDecodeError, ValidationError, ValueError) as first_error:
        # Single cautious repair retry as planned in Round 1 architecture
        repair_prompt = build_repair_prompt(
            client_message=client_message,
            broken_output=raw_text,
            validation_error=str(first_error),
        )
        repair_candidates = [model_used] + [m for m in candidates if m != model_used]
        repair_response, model_used = _generate_with_fallback(
            client, repair_candidates, repair_prompt, config
        )

        repair_text = getattr(repair_response, "text", None) or ""
        try:
            return _parse_analysis_json(repair_text), True, model_used
        except (json.JSONDecodeError, ValidationError, ValueError) as second_error:
            raise BriefReadyServiceError(
                "The AI returned an invalid response format twice in a row. Please try analyzing again.",
                code="INVALID_MODEL_OUTPUT",
                status_code=502,
            ) from second_error
