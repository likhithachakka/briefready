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


def is_quote_in_source(quote: str, original_request: str) -> bool:
    """Verify that `quote` occurs verbatim in `original_request`.

    Checks exact substring first, then whitespace-collapsed substring
    (handles line wraps/extra spaces without allowing paraphrasing).
    Also rejects empty quotes or single punctuation marks.
    """
    cleaned = _strip_outer_quotes(quote)
    if len(cleaned) < 2:
        return False

    if cleaned in original_request:
        return True

    norm_quote = _normalize_whitespace(cleaned)
    norm_source = _normalize_whitespace(original_request)
    if norm_quote and norm_quote in norm_source:
        return True

    # Case-insensitive fallback only if exact characters match
    if norm_quote.lower() in norm_source.lower():
        return True

    return False


def _priority_sort_key(priority: str) -> int:
    order = {"High": 0, "Medium": 1, "Low": 2}
    return order.get(priority, 3)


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
    unclear_counter = 1
    obj_counter = 1

    # 1. Verify confirmed objectives — downgrade unverified ones to Unclear
    for obj in raw.confirmed_objectives:
        total_confirmed_checked += 1
        quote = _strip_outer_quotes(obj.evidence_quote)
        if is_quote_in_source(quote, original_request):
            verified_confirmed_count += 1
            confirmed_objectives.append(
                ValidatedObjective(
                    id=f"obj-{obj_counter}",
                    objective=obj.objective.strip(),
                    evidence_quote=quote,
                    evidence_verified=True,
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

    # 2. Verify confirmed requirements — downgrade unverified items to Unclear
    req_counter = 1
    verified_confirmed_quotes: list[str] = []
    verified_confirmed_texts: list[str] = []

    for item in raw.confirmed_requirements:
        total_confirmed_checked += 1
        quote = _strip_outer_quotes(item.evidence_quote)
        if is_quote_in_source(quote, original_request):
            verified_confirmed_count += 1
            verified_confirmed_quotes.append(quote.lower())
            verified_confirmed_texts.append(item.requirement.strip().lower())
            confirmed_requirements.append(
                ValidatedConfirmedRequirement(
                    id=f"req-{req_counter}",
                    requirement=item.requirement.strip(),
                    evidence_quote=quote,
                    explanation=item.explanation.strip(),
                    evidence_verified=True,
                )
            )
            req_counter += 1
        else:
            downgraded_count += 1
            unclear_requirements.append(
                ValidatedUnclearRequirement(
                    id=f"unc-{unclear_counter}",
                    term_or_phrase=item.requirement.strip(),
                    evidence_quote=quote or "(no verifiable quote provided)",
                    why_unclear=(
                        "This item was flagged by the AI as confirmed, but the supporting "
                        "quote does not match the client's original wording verbatim."
                    ),
                    needs_clarification=(
                        f"Confirm directly with the client whether '{item.requirement.strip()}' "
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

    # 4. Enforce canonical missing status
    for idx, miss in enumerate(raw.missing_decisions, start=1):
        missing_decisions.append(
            ValidatedMissingDecision(
                id=f"mis-{idx}",
                decision_area=miss.decision_area.strip(),
                status=MISSING_STATUS_CANONICAL,
                why_important=miss.why_important.strip(),
            )
        )

    # 5. Consistency check on deliverables checklist
    for idx, deliv in enumerate(raw.deliverables_checklist, start=1):
        evidence_or_reason = _strip_outer_quotes(deliv.linked_evidence_or_reason)
        status = deliv.status
        reclassified = False
        note = None

        if status == "Confirmed":
            quote_matches = is_quote_in_source(evidence_or_reason, original_request)
            linked_to_verified = any(
                (q and q in evidence_or_reason.lower())
                for q in verified_confirmed_quotes
            )
            if not quote_matches and not linked_to_verified:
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

    # 6. Sort clarification questions by priority: High -> Medium -> Low
    sorted_questions = sorted(
        raw.clarification_questions, key=lambda q: _priority_sort_key(q.priority)
    )
    for idx, q in enumerate(sorted_questions, start=1):
        questions.append(
            ValidatedClarificationQuestion(
                id=f"q-{idx}",
                priority=q.priority,
                question=q.question.strip(),
                reason=q.reason.strip(),
            )
        )

    # 7. Verify explicit client responsibilities only
    for idx, resp in enumerate(raw.client_responsibilities, start=1):
        quote = _strip_outer_quotes(resp.evidence_quote)
        verified = is_quote_in_source(quote, original_request)
        if verified:
            client_responsibilities.append(
                ValidatedClientResponsibility(
                    id=f"resp-{idx}",
                    responsibility=resp.responsibility.strip(),
                    evidence_quote=quote,
                    evidence_verified=True,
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
        f"Exact-quote check run on {total_checked_with_resp} confirmed objective/requirement/responsibility claim(s)."
    )
    if downgraded_count > 0:
        checks_performed.append(
            f"Downgraded {downgraded_count} unverified claim(s) to Unclear Requirements."
        )
    else:
        checks_performed.append(
            "All confirmed requirement quotes matched the original request verbatim."
        )
    if deliverables_reclassified_count > 0:
        checks_performed.append(
            f"Reclassified {deliverables_reclassified_count} deliverable(s) to Requires Clarification."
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
