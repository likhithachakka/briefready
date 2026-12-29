"""Deterministic Evidence-First validator for BriefReady.

Why this module matters:
Instead of blindly trusting the LLM's output, BriefReady programmatically checks
every claimed quote against the exact original client request submitted by the
user. Any "Confirmed" claim whose quote cannot be verified verbatim is
automatically downgraded to "Unclear" with an explanation, and any deliverable
marked "Confirmed" without verified backing is reclassified to
"Requires Clarification".
"""

from __future__ import annotations

import re
from app.schemas import (
    BriefAnalysisResponse,
    GeminiBriefAnalysis,
    RawDraftProjectBrief,
    ValidatedClarificationQuestion,
    ValidatedClientResponsibility,
    ValidatedConfirmedRequirement,
    ValidatedDeliverable,
    ValidatedMissingDecision,
    ValidatedObjective,
    ValidatedUnclearRequirement,
    VerificationSummary,
)

MISSING_STATUS_CANONICAL = "Not mentioned in the original request."


def _normalize_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _strip_outer_quotes(quote: str) -> str:
    cleaned = quote.strip()
    pairs = [('"', '"'), ("'", "'"), ("“", "”"), ("‘", "’")]
    for left, right in pairs:
        if len(cleaned) >= 2 and cleaned.startswith(left) and cleaned.endswith(right):
            cleaned = cleaned[1:-1].strip()
    return cleaned


_ALLOWED_SHORT_TERMS = frozenset({"ui", "ux", "ai", "pr", "ad"})
_TRIVIAL_STOPWORDS = frozenset(
    {
        "the", "and", "for", "with", "that", "this", "from", "have", "need",
        "want", "make", "like", "very", "also", "some", "more", "will", "can",
        "our", "your", "you", "they", "them", "are", "was", "were", "has",
        "had", "not", "but", "into", "about", "just", "please",
    }
)


def verify_quote_match(quote: str, original_request: str) -> str:
    """Return match classification for `quote` in `original_request`.

    Returns one of: 'exact', 'normalized', 'case_insensitive', or 'unmatched'.
    Rejects empty quotes, punctuation-only tokens, trivial stopwords, and
    2-char substrings unless they are recognized domain acronyms (UI/UX/AI/etc.).
    """
    cleaned = _strip_outer_quotes(quote)
    if not cleaned:
        return "unmatched"

    alnum_only = re.sub(r"[^a-zA-Z0-9]", "", cleaned)
    lower_cleaned = cleaned.lower()
    if len(alnum_only) < 3 and lower_cleaned not in _ALLOWED_SHORT_TERMS:
        return "unmatched"
    if _normalize_whitespace(lower_cleaned) in _TRIVIAL_STOPWORDS:
        return "unmatched"

    if cleaned in original_request:
        return "exact"

    norm_quote = _normalize_whitespace(cleaned)
    norm_source = _normalize_whitespace(original_request)
    if norm_quote and norm_quote in norm_source:
        return "normalized"

    if norm_quote and norm_quote.lower() in norm_source.lower():
        return "case_insensitive"

    return "unmatched"


def is_quote_in_source(quote: str, original_request: str) -> bool:
    """Verify that `quote` occurs verbatim (exact, normalized, or case-insensitive) in `original_request`."""
    return verify_quote_match(quote, original_request) != "unmatched"


def _priority_sort_key(priority: str) -> int:
    order = {"High": 0, "Medium": 1, "Low": 2}
    return order.get(priority, 3)


# Deterministic baseline of universally critical decision areas.
# Each entry is: (canonical_label, area_keywords, source_presence_regex, why_important)
# An area is ONLY appended as missing if it is neither already covered by the
# LLM's missing_decisions nor clearly mentioned in the client's original text.
_UNIVERSAL_MISSING_CHECKS: list[tuple[str, tuple[str, ...], str, str]] = [
    (
        "Budget",
        ("budget", "cost", "pricing", "price", "fee", "spend", "investment"),
        r"(\$\s*\d|₹\s*\d|€\s*\d|£\s*\d|\b\d+\s*(usd|inr|eur|gbp|dollars|rupees|k)\b|\bbudget\s*(is|of|:))",
        "Budget defines feasible scope, tooling choices, and delivery depth.",
    ),
    (
        "Timeline / Deadline",
        ("timeline", "deadline", "launch date", "delivery date", "timeframe", "schedule", "due date"),
        r"(\bby\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|monday|tuesday|wednesday|thursday|friday|saturday|sunday|next\s+week|end\s+of)\b|\bin\s+\d+\s*(day|week|month)s?\b|\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b|\bdeadline\s*(is|:))",
        "A concrete target date or timeframe is required to plan milestones and availability.",
    ),
    (
        "Target Audience",
        ("target audience", "audience", "end user", "end-user", "customer segment", "demographics", "who will use"),
        r"\b(target\s+audience|audience\s+is|aimed\s+at|designed\s+for|built\s+for|for\s+(b2b|b2c|students|parents|pet\s+owners|doctors|founders|small\s+business|teenagers|kids|seniors|enterprise))",
        "Knowing who the project serves guides messaging, UX decisions, and priorities.",
    ),
    (
        "Design References / Brand Guidelines",
        ("reference", "brand guideline", "style guide", "branding", "visual style", "inspiration"),
        r"\b(brand\s+guideline|style\s+guide|reference\s+(site|website|app|link|url)|inspiration\s*:|figma\s+link|hex\s*#|color\s+palette\s+is)",
        "Concrete visual references or brand guidelines prevent subjective rework.",
    ),
    (
        "Content / Asset Responsibility",
        ("content", "copywriting", "asset", "product catalog", "source footage", "raw footage", "photography", "images"),
        r"\b(i\s+will\s+(provide|send|supply|share)|we\s+will\s+(provide|send|supply|share)|client\s+(will\s+)?provid|have\s+raw\s+(footage|recordings|podcast|photos|copy)|already\s+have\s+(content|assets|copy|photos|footage))",
        "Clarifies whether the client or freelancer provides text, media, data, or source files.",
    ),
]


def _ensure_core_missing_decisions(
    original_request: str,
    missing_decisions: list[ValidatedMissingDecision],
    project_type: str,
) -> int:
    """Append canonical Missing entries for omitted universal decision areas.

    Never invents answers — always uses MISSING_STATUS_CANONICAL.
    Returns the number of missing decision items added by this check.
    """
    existing_areas = " | ".join(m.decision_area.lower() for m in missing_decisions)
    source_lower = original_request.lower()
    added = 0
    next_idx = len(missing_decisions) + 1

    checks = list(_UNIVERSAL_MISSING_CHECKS)
    if any(
        k in project_type.lower()
        for k in ("website", "web", "e-commerce", "ecommerce", "mobile", "app", "software")
    ):
        checks.append(
            (
                "Platform / Device Scope",
                ("platform", "device", "ios", "android", "desktop", "mobile app", "web only", "browser"),
                r"\b(ios|android|web[\s-]only|desktop\s+app|cross[\s-]platform|react\s+native|flutter|shopify|wordpress|webflow)\b",
                "Clarifies which target platforms/devices must be built and tested.",
            )
        )

    for label, area_keywords, source_pattern, why in checks:
        already_listed = any(kw in existing_areas for kw in area_keywords)
        if already_listed:
            continue
        explicitly_present = bool(re.search(source_pattern, source_lower))
        if explicitly_present:
            continue
        missing_decisions.append(
            ValidatedMissingDecision(
                id=f"mis-{next_idx}",
                decision_area=label,
                status=MISSING_STATUS_CANONICAL,
                why_important=why,
            )
        )
        existing_areas += f" | {label.lower()}"
        next_idx += 1
        added += 1

    return added


def validate_and_enrich_analysis(
    original_request: str,
    raw: GeminiBriefAnalysis,
    model_used: str,
    repaired_json: bool = False,
) -> BriefAnalysisResponse:
    """Run programmatic evidence, missing-field, and consistency checks."""
    checks_performed: list[str] = []

    confirmed_objectives: list[ValidatedObjective] = []
    confirmed_requirements: list[ValidatedConfirmedRequirement] = []
    unclear_requirements: list[ValidatedUnclearRequirement] = []
    missing_decisions: list[ValidatedMissingDecision] = []
    deliverables: list[ValidatedDeliverable] = []
    questions: list[ValidatedClarificationQuestion] = []
    client_responsibilities: list[ValidatedClientResponsibility] = []

    total_confirmed_checked = 0
    verified_confirmed_count = 0
    downgraded_count = 0
    verified_unclear_count = 0
    deliverables_reclassified_count = 0
    duplicate_reqs_removed = 0
    match_type_counts = {"exact": 0, "normalized": 0, "case_insensitive": 0}
    overlap_warnings: list[str] = []
    unclear_counter = 1
    obj_counter = 1

    # Pre-index normalized unclear quotes for collision / overlap checks (Rule 6)
    unclear_quote_keys: set[str] = set()
    unclear_phrases: list[str] = []
    for item in raw.unclear_requirements:
        cleaned_unc = _strip_outer_quotes(item.evidence_quote)
        norm_unc = _normalize_whitespace(cleaned_unc).lower()
        if norm_unc:
            unclear_quote_keys.add(norm_unc)
            unclear_phrases.append(cleaned_unc)

    # 1. Verify confirmed objectives — downgrade unverified ones to Unclear
    for obj in raw.confirmed_objectives:
        total_confirmed_checked += 1
        quote = _strip_outer_quotes(obj.evidence_quote)
        match_type = verify_quote_match(quote, original_request)
        if match_type != "unmatched":
            verified_confirmed_count += 1
            match_type_counts[match_type] += 1
            confirmed_objectives.append(
                ValidatedObjective(
                    id=f"obj-{obj_counter}",
                    objective=obj.objective.strip(),
                    evidence_quote=quote,
                    evidence_verified=True,
                    match_type=match_type,
                )
            )
            obj_counter += 1
        else:
            downgraded_count += 1
            unclear_requirements.append(
                ValidatedUnclearRequirement(
                    id=f"unc-{unclear_counter}",
                    term_or_phrase=f"Objective: {obj.objective.strip()}",
                    evidence_quote=quote or "(no verifiable quote provided)",
                    why_unclear=(
                        "This objective was flagged by the AI as confirmed, but the supporting "
                        "quote does not match the client's original wording verbatim."
                    ),
                    needs_clarification=(
                        f"Confirm directly with the client whether '{obj.objective.strip()}' "
                        "is an agreed project objective."
                    ),
                    evidence_verified=False,
                    downgraded_from_confirmed=True,
                    verification_note=(
                        "Automatically downgraded from Confirmed Objectives to Unclear because "
                        "the exact quote was not found in the input."
                    ),
                )
            )
            unclear_counter += 1

    # 2. Verify confirmed requirements — deduplicate, block unclear collisions, downgrade unverified items
    req_counter = 1
    verified_confirmed_quotes: set[str] = set()
    seen_req_keys: set[str] = set()

    for item in raw.confirmed_requirements:
        req_text = item.requirement.strip()
        req_key = _normalize_whitespace(req_text).lower()
        quote = _strip_outer_quotes(item.evidence_quote)
        quote_key = _normalize_whitespace(quote).lower()

        dedup_key = f"{req_key}||{quote_key}"
        if dedup_key in seen_req_keys:
            duplicate_reqs_removed += 1
            continue
        seen_req_keys.add(dedup_key)

        total_confirmed_checked += 1
        match_type = verify_quote_match(quote, original_request)

        # Rule 6: Exact quote collision with Unclear -> downgrade Confirmed to Unclear
        if match_type != "unmatched" and quote_key in unclear_quote_keys:
            downgraded_count += 1
            unclear_requirements.append(
                ValidatedUnclearRequirement(
                    id=f"unc-{unclear_counter}",
                    term_or_phrase=req_text,
                    evidence_quote=quote,
                    why_unclear=(
                        "This exact phrase was classified as both Confirmed and Unclear. "
                        "Per Rule 6 (Uncertainty), conflicting classifications default to Unclear."
                    ),
                    needs_clarification=(
                        f"Confirm the concrete scope behind '{req_text}' before marking it confirmed."
                    ),
                    evidence_verified=True,
                    downgraded_from_confirmed=True,
                    verification_note=(
                        "Automatically downgraded from Confirmed to Unclear because the same "
                        "verbatim quote was also flagged as ambiguous."
                    ),
                )
            )
            unclear_counter += 1
            continue

        if match_type != "unmatched":
            verified_confirmed_count += 1
            match_type_counts[match_type] += 1
            verified_confirmed_quotes.add(quote_key)
            confirmed_requirements.append(
                ValidatedConfirmedRequirement(
                    id=f"req-{req_counter}",
                    requirement=req_text,
                    evidence_quote=quote,
                    explanation=item.explanation.strip(),
                    evidence_verified=True,
                    match_type=match_type,
                )
            )
            # Detect non-identical substring overlap with ambiguous phrases
            for amb in unclear_phrases:
                amb_norm = _normalize_whitespace(amb).lower()
                if amb_norm and amb_norm != quote_key and len(amb_norm) >= 3:
                    if re.search(rf"\b{re.escape(amb_norm)}\b", quote_key):
                        overlap_warnings.append(
                            f"Confirmed quote \"{quote}\" also contains ambiguous phrase \"{amb}\"."
                        )
            req_counter += 1
        else:
            downgraded_count += 1
            unclear_requirements.append(
                ValidatedUnclearRequirement(
                    id=f"unc-{unclear_counter}",
                    term_or_phrase=req_text,
                    evidence_quote=quote or "(no verifiable quote provided)",
                    why_unclear=(
                        "This item was flagged by the AI as confirmed, but the supporting "
                        "quote does not match the client's original wording verbatim."
                    ),
                    needs_clarification=(
                        f"Confirm directly with the client whether '{req_text}' "
                        "is an agreed requirement before adding it to scope."
                    ),
                    evidence_verified=False,
                    downgraded_from_confirmed=True,
                    verification_note=(
                        "Automatically downgraded from Confirmed to Unclear by BriefReady's "
                        "evidence validator because the exact quote was not found in the input."
                    ),
                )
            )
            unclear_counter += 1

    # 3. Verify unclear requirement quotes
    for item in raw.unclear_requirements:
        quote = _strip_outer_quotes(item.evidence_quote)
        verified = is_quote_in_source(quote, original_request)
        if verified:
            verified_unclear_count += 1
        unclear_requirements.append(
            ValidatedUnclearRequirement(
                id=f"unc-{unclear_counter}",
                term_or_phrase=item.term_or_phrase.strip(),
                evidence_quote=quote,
                why_unclear=item.why_unclear.strip(),
                needs_clarification=item.needs_clarification.strip(),
                evidence_verified=verified,
                downgraded_from_confirmed=False,
                verification_note=None
                if verified
                else "Quote could not be matched verbatim — double-check against original text.",
            )
        )
        unclear_counter += 1

    # 4. Enforce canonical missing status + deterministic baseline missing-field check
    for idx, miss in enumerate(raw.missing_decisions, start=1):
        missing_decisions.append(
            ValidatedMissingDecision(
                id=f"mis-{idx}",
                decision_area=miss.decision_area.strip(),
                status=MISSING_STATUS_CANONICAL,
                why_important=miss.why_important.strip(),
            )
        )
    baseline_missing_added = _ensure_core_missing_decisions(
        original_request=original_request,
        missing_decisions=missing_decisions,
        project_type=raw.project_type.strip(),
    )

    # 5. Strict consistency check on deliverables checklist
    for idx, deliv in enumerate(raw.deliverables_checklist, start=1):
        evidence_or_reason = _strip_outer_quotes(deliv.linked_evidence_or_reason)
        evidence_key = _normalize_whitespace(evidence_or_reason).lower()
        status = deliv.status
        reclassified = False
        note = None

        if status == "Confirmed":
            backed_by_unclear = evidence_key in unclear_quote_keys
            exact_verified_ref = evidence_key in verified_confirmed_quotes
            quote_matches = is_quote_in_source(evidence_or_reason, original_request)
            if backed_by_unclear:
                status = "Requires Clarification"
                reclassified = True
                deliverables_reclassified_count += 1
                note = (
                    "Reclassified from Confirmed to Requires Clarification because its supporting "
                    "phrase is flagged as ambiguous under Unclear Requirements."
                )
            elif not quote_matches and not exact_verified_ref:
                status = "Requires Clarification"
                reclassified = True
                deliverables_reclassified_count += 1
                note = (
                    "Reclassified from Confirmed to Requires Clarification because no "
                    "verbatim client quote supported this deliverable."
                )

        deliverables.append(
            ValidatedDeliverable(
                id=f"del-{idx}",
                item=deliv.item.strip(),
                status=status,
                linked_evidence_or_reason=evidence_or_reason,
                reclassified_by_validator=reclassified,
                verification_note=note,
            )
        )

    # 6. Link questions to unclear/missing items, cover uncovered baseline decisions, and sort High -> Medium -> Low
    def _infer_related_to(q_text: str, q_reason: str) -> str | None:
        haystack = f"{q_text} {q_reason}".lower()
        for unc in unclear_requirements:
            term = unc.term_or_phrase.strip()
            quote_clean = unc.evidence_quote.strip().lower()
            if (term and term.lower() in haystack) or (
                len(quote_clean) >= 3 and quote_clean in haystack
            ):
                return term
        for miss in missing_decisions:
            area = miss.decision_area.strip()
            area_words = [
                w for w in re.split(r"[^a-z0-9]+", area.lower()) if len(w) >= 4
            ]
            if any(w in haystack for w in area_words):
                return area
        return None

    question_candidates: list[tuple[str, str, str, str | None]] = []
    for q in raw.clarification_questions:
        q_text = q.question.strip()
        q_reason = q.reason.strip()
        rel = (q.related_to or "").strip() or _infer_related_to(q_text, q_reason)
        question_candidates.append((q.priority, q_text, q_reason, rel))

    _baseline_question_templates: dict[str, tuple[str, str]] = {
        "Budget": (
            "High",
            "Do you have a target budget or cost range for this project?",
        ),
        "Timeline / Deadline": (
            "High",
            "What is your target deadline or expected launch date?",
        ),
        "Target Audience": (
            "Medium",
            "Who is the primary target audience or end user for this project?",
        ),
        "Design References / Brand Guidelines": (
            "Medium",
            "Do you have existing brand guidelines or 2–3 reference examples you like?",
        ),
        "Content / Asset Responsibility": (
            "Medium",
            "Will you provide the content/assets (text, images, source files), or should those be included?",
        ),
        "Platform / Device Scope": (
            "High",
            "Which platform(s) and devices need to be supported (e.g., web only, iOS, Android, desktop)?",
        ),
    }

    combined_q_text = " ".join(f"{qt} {qr} {rel or ''}".lower() for _, qt, qr, rel in question_candidates)
    for miss in missing_decisions:
        template = _baseline_question_templates.get(miss.decision_area)
        if not template:
            continue
        keywords = [
            w for w in re.split(r"[^a-z0-9]+", miss.decision_area.lower()) if len(w) >= 4
        ]
        # Extra synonym checks so we never duplicate an already-covered question
        synonym_map = {
            "Budget": ("budget", "cost", "price", "pricing", "spend"),
            "Timeline / Deadline": ("timeline", "deadline", "launch", "date", "week", "month", "schedule"),
            "Target Audience": ("audience", "user", "customer", "demographic"),
            "Design References / Brand Guidelines": ("reference", "brand", "style", "example", "guideline"),
            "Content / Asset Responsibility": ("content", "asset", "footage", "photo", "catalog", "copy", "provide"),
            "Platform / Device Scope": ("platform", "ios", "android", "device", "web", "mobile", "desktop"),
        }
        all_kws = set(keywords) | set(synonym_map.get(miss.decision_area, ()))
        if any(kw in combined_q_text for kw in all_kws):
            continue
        prio, text = template
        question_candidates.append(
            (
                prio,
                text,
                f"{miss.decision_area} was not mentioned in the original request.",
                miss.decision_area,
            )
        )
        combined_q_text += f" {text.lower()} {miss.decision_area.lower()}"

    sorted_questions = sorted(
        question_candidates, key=lambda item: _priority_sort_key(item[0])
    )
    for idx, (prio, q_text, q_reason, rel) in enumerate(sorted_questions, start=1):
        questions.append(
            ValidatedClarificationQuestion(
                id=f"q-{idx}",
                priority=prio,
                question=q_text,
                reason=q_reason,
                related_to=rel,
            )
        )

    # 7. Verify explicit client responsibilities only
    for idx, resp in enumerate(raw.client_responsibilities, start=1):
        quote = _strip_outer_quotes(resp.evidence_quote)
        match_type = verify_quote_match(quote, original_request)
        if match_type != "unmatched":
            match_type_counts[match_type] += 1
            client_responsibilities.append(
                ValidatedClientResponsibility(
                    id=f"resp-{idx}",
                    responsibility=resp.responsibility.strip(),
                    evidence_quote=quote,
                    evidence_verified=True,
                    match_type=match_type,
                )
            )
        else:
            # Do not keep unverified responsibilities as established facts
            downgraded_count += 1
            unclear_requirements.append(
                ValidatedUnclearRequirement(
                    id=f"unc-{unclear_counter}",
                    term_or_phrase=f"Client responsibility: {resp.responsibility.strip()}",
                    evidence_quote=quote or "(no verifiable quote provided)",
                    why_unclear=(
                        "This client responsibility was not supported by an exact quote in the "
                        "original request."
                    ),
                    needs_clarification=(
                        "Confirm who is responsible for providing this item before starting work."
                    ),
                    evidence_verified=False,
                    downgraded_from_confirmed=True,
                    verification_note=(
                        "Moved out of established client responsibilities because the supporting "
                        "quote was not found verbatim in the input."
                    ),
                )
            )
            unclear_counter += 1

    # 8. Rebuild draft brief lists to stay strictly consistent with verified items
    draft_brief = RawDraftProjectBrief(
        project_overview=raw.draft_project_brief.project_overview.strip()
        or raw.project_overview.strip(),
        confirmed_objectives=[
            f'{o.objective} ("{o.evidence_quote}")'
            for o in confirmed_objectives
            if o.evidence_verified
        ],
        confirmed_requirements=[
            f'{r.requirement} ("{r.evidence_quote}")' for r in confirmed_requirements
        ],
        unclear_requirements=[
            f"{u.term_or_phrase} — {u.needs_clarification}"
            for u in unclear_requirements
        ],
        missing_decisions=[
            f"{m.decision_area}: {MISSING_STATUS_CANONICAL}" for m in missing_decisions
        ],
        expected_deliverables=[
            f"[{'Confirmed' if d.status == 'Confirmed' else 'Pending Clarification'}] {d.item}"
            for d in deliverables
        ],
        client_responsibilities=[
            f'{r.responsibility} ("{r.evidence_quote}")' for r in client_responsibilities
        ],
        pending_clarifications=[
            f"[{q.priority}] {q.question}"
            for q in questions
            if q.priority in ("High", "Medium")
        ]
        or [q.question for q in questions],
        scope_limitations=raw.draft_project_brief.scope_limitations
        or [
            "Only items listed under Confirmed Requirements are included in the preliminary scope.",
            "All unclear requirements, missing decisions, and third-party costs remain out of scope until confirmed in writing by the client.",
        ],
    )

    # 9. Compute honest Evidence Integrity Score (objectives + requirements + responsibilities)
    total_checked_with_resp = total_confirmed_checked + len(raw.client_responsibilities)
    verified_total = verified_confirmed_count + len(client_responsibilities)
    if total_checked_with_resp > 0:
        integrity_score = round((verified_total / total_checked_with_resp) * 100, 1)
    else:
        integrity_score = 100.0

    checks_performed.append(
        f"Exact-quote check run on {total_checked_with_resp} confirmed objective/requirement/responsibility claim(s) "
        f"(exact: {match_type_counts['exact']}, whitespace-normalized: {match_type_counts['normalized']}, "
        f"case-insensitive: {match_type_counts['case_insensitive']})."
    )
    if downgraded_count > 0:
        checks_performed.append(
            f"Downgraded {downgraded_count} unverified/conflicting claim(s) to Unclear Requirements."
        )
    else:
        checks_performed.append(
            "All confirmed requirement quotes matched the original request verbatim."
        )
    if duplicate_reqs_removed > 0:
        checks_performed.append(
            f"Removed {duplicate_reqs_removed} duplicate confirmed requirement(s)."
        )
    for warn in overlap_warnings:
        checks_performed.append(f"Overlap note: {warn}")
    if deliverables_reclassified_count > 0:
        checks_performed.append(
            f"Reclassified {deliverables_reclassified_count} deliverable(s) to Requires Clarification."
        )
    if baseline_missing_added > 0:
        checks_performed.append(
            f"Added {baseline_missing_added} omitted universal missing decision(s) via baseline check."
        )
    checks_performed.append(
        f"Enforced canonical missing status on {len(missing_decisions)} missing decision(s)."
    )
    checks_performed.append(
        "Synchronized draft project brief sections with verified items for consistency."
    )

    summary = VerificationSummary(
        total_confirmed_checked=total_checked_with_resp,
        verified_confirmed_count=verified_total,
        downgraded_count=downgraded_count,
        verified_unclear_count=verified_unclear_count,
        deliverables_reclassified_count=deliverables_reclassified_count,
        evidence_integrity_score=integrity_score,
        checks_performed=checks_performed,
        model_used=model_used,
        repaired_json=repaired_json,
    )

    return BriefAnalysisResponse(
        original_request=original_request,
        project_type=raw.project_type.strip() or "General / Multi-Discipline",
        project_overview=raw.project_overview.strip(),
        confirmed_objectives=confirmed_objectives,
        confirmed_requirements=confirmed_requirements,
        unclear_requirements=unclear_requirements,
        missing_decisions=missing_decisions,
        deliverables_checklist=deliverables,
        clarification_questions=questions,
        client_responsibilities=client_responsibilities,
        draft_project_brief=draft_brief,
        verification_summary=summary,
    )
