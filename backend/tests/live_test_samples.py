"""Standalone live verification script for BriefReady using a REAL Gemini API key.

Usage:
    export GEMINI_API_KEY="your_real_key"
    python tests/live_test_samples.py

Runs 5 diverse freelance project briefs through the real FastAPI + Gemini pipeline
and checks quote integrity, unclear detection, missing decisions, and consistency.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.config import get_settings
from app.gemini_service import analyze_with_gemini
from app.validator import validate_and_enrich_analysis

SAMPLES = [
    (
        "E-commerce Website",
        "Hi! Build a website like Amazon to sell eco-friendly home products. "
        "It should look modern and professional, accept online payments, and be finished ASAP.",
    ),
    (
        "Mobile App",
        "We want a mobile application for pet owners to book local dog walkers. "
        "Please make it user-friendly, clean, and fast with in-app chat.",
    ),
    (
        "Graphic Design",
        "Need an eye-catching brand logo, business card, and social media banner "
        "for our new specialty coffee shop. Keep it trendy and minimal.",
    ),
    (
        "Video Editing",
        "I have raw podcast episodes and need 8 short clips edited for Instagram Reels "
        "and YouTube Shorts. Make them super engaging with captions so they go viral.",
    ),
    (
        "Digital Marketing",
        "Please handle digital marketing for our online coding bootcamp. "
        "We want lots of quality leads quickly at an affordable cost.",
    ),
]


def main() -> int:
    settings = get_settings()
    if not settings.is_gemini_configured:
        print("ERROR: Set GEMINI_API_KEY in your environment or backend/.env before running live tests.")
        return 1

    print(f"Running {len(SAMPLES)} live tests with model: {settings.gemini_model}\n")
    for label, text in SAMPLES:
        print(f"=== {label} ===")
        raw, repaired, model_used = analyze_with_gemini(text, settings)
        result = validate_and_enrich_analysis(text, raw, model_used, repaired)
        vs = result.verification_summary
        print(f"  Model Used:         {vs.model_used}")
        print(f"  Detected Type:      {result.project_type}")
        print(f"  Confirmed Reqs:     {len(result.confirmed_requirements)}")
        print(f"  Unclear Reqs:       {len(result.unclear_requirements)} (downgraded: {vs.downgraded_count})")
        print(f"  Missing Decisions:  {len(result.missing_decisions)}")
        print(f"  Deliverables:       {len(result.deliverables_checklist)}")
        print(f"  Questions:          {len(result.clarification_questions)}")
        print(f"  Integrity Score:    {vs.evidence_integrity_score}% ({vs.verified_confirmed_count}/{vs.total_confirmed_checked})")
        print(f"  JSON Repaired:      {vs.repaired_json}\n")

    print("Live test suite completed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
