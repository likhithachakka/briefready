"""Unit tests for the deterministic Evidence-First validator."""

from app.schemas import (
    GeminiBriefAnalysis,
    RawClarificationQuestion,
    RawClientResponsibility,
    RawConfirmedRequirement,
    RawDeliverable,
    RawDraftProjectBrief,
    RawMissingDecision,
    RawObjective,
    RawUnclearRequirement,
)
from app.validator import is_quote_in_source, validate_and_enrich_analysis


def _base_brief() -> RawDraftProjectBrief:
    return RawDraftProjectBrief(
        project_overview="Overview text.",
        confirmed_objectives=[],
        confirmed_requirements=[],
        unclear_requirements=[],
        missing_decisions=[],
        expected_deliverables=[],
        client_responsibilities=[],
        pending_clarifications=[],
        scope_limitations=[],
    )


def test_exact_quote_matching():
    source = "Build a website like Amazon\nwith online payments   and fast checkout."
    assert is_quote_in_source("website like Amazon", source) is True
    assert is_quote_in_source('"online payments"', source) is True
    assert is_quote_in_source("online payments and fast checkout", source) is True
    assert is_quote_in_source("Stripe payment gateway", source) is False
    assert is_quote_in_source("", source) is False
    assert is_quote_in_source(".", source) is False


def test_hallucinated_confirmed_requirement_is_downgraded():
    source = "I need a modern website to sell handmade candles online."
    raw = GeminiBriefAnalysis(
        project_type="E-commerce Development",
        project_overview="A website to sell handmade candles online.",
        confirmed_objectives=[
            RawObjective(objective="Sell candles online", evidence_quote="sell handmade candles online")
        ],
        confirmed_requirements=[
            RawConfirmedRequirement(
                requirement="Online candle sales",
                evidence_quote="sell handmade candles online",
                explanation="Explicitly requested by the client.",
            ),
            RawConfirmedRequirement(
                requirement="Stripe payment gateway integration",
                evidence_quote="use Stripe for checkout",  # FABRICATED quote!
                explanation="Assumed by AI.",
            ),
        ],
        unclear_requirements=[
            RawUnclearRequirement(
                term_or_phrase="Modern website",
                evidence_quote="modern website",
                why_unclear="Design style is subjective.",
                needs_clarification="Ask for visual references.",
            )
        ],
        missing_decisions=[
            RawMissingDecision(
                decision_area="Budget",
                status="Probably $500",  # Should be overwritten to canonical status!
                why_important="Determines scope and tooling.",
            )
        ],
        deliverables_checklist=[
            RawDeliverable(
                item="Candle store frontend",
                status="Confirmed",
                linked_evidence_or_reason="sell handmade candles online",
            ),
            RawDeliverable(
                item="Stripe webhook backend",
                status="Confirmed",
                linked_evidence_or_reason="Stripe payment setup",  # Unsupported!
            ),
        ],
        clarification_questions=[
            RawClarificationQuestion(
                priority="Low", question="Do you want a favicon?", reason="Branding detail."
            ),
            RawClarificationQuestion(
                priority="High", question="What is your target budget?", reason="Budget missing."
            ),
            RawClarificationQuestion(
                priority="Medium", question="How many products at launch?", reason="Catalog size missing."
            ),
        ],
        client_responsibilities=[
            RawClientResponsibility(
                responsibility="Provide product photos",
                evidence_quote="I will send product photos later",  # FABRICATED!
            )
        ],
        draft_project_brief=_base_brief(),
    )

    result = validate_and_enrich_analysis(source, raw, model_used="test-model")

    # Original request preserved verbatim
    assert result.original_request == source

    # Only verified confirmed requirement stays confirmed
    assert len(result.confirmed_requirements) == 1
    assert result.confirmed_requirements[0].requirement == "Online candle sales"

    # Both fabricated requirement and fabricated client responsibility downgraded to unclear
    downgraded = [u for u in result.unclear_requirements if u.downgraded_from_confirmed]
    assert len(downgraded) == 2
    assert len(result.client_responsibilities) == 0

    # Canonical missing status enforced
    assert result.missing_decisions[0].status == "Not mentioned in the original request."

    # Unsupported confirmed deliverable reclassified
    assert result.deliverables_checklist[0].status == "Confirmed"
    assert result.deliverables_checklist[1].status == "Requires Clarification"
    assert result.deliverables_checklist[1].reclassified_by_validator is True

    # Questions sorted High -> Medium -> Low
    assert [q.priority for q in result.clarification_questions] == ["High", "Medium", "Low"]

    # Integrity score reflects 2 verified (1 objective + 1 req) out of 4 checked claims (50.0%)
    assert result.verification_summary.total_confirmed_checked == 4
    assert result.verification_summary.verified_confirmed_count == 2
    assert result.verification_summary.downgraded_count == 2
    assert result.verification_summary.evidence_integrity_score == 50.0
    assert result.verification_summary.deliverables_reclassified_count == 1


def test_unverified_objective_is_downgraded():
    source = "Need a logo and banner for my coffee shop opening soon."
    raw = GeminiBriefAnalysis(
        project_type="Graphic Design",
        project_overview="Logo and banner for coffee shop.",
        confirmed_objectives=[
            RawObjective(
                objective="Launch online store",
                evidence_quote="sell coffee beans worldwide",  # FABRICATED!
            )
        ],
        confirmed_requirements=[],
        unclear_requirements=[],
        missing_decisions=[],
        deliverables_checklist=[],
        clarification_questions=[],
        client_responsibilities=[],
        draft_project_brief=_base_brief(),
    )
    result = validate_and_enrich_analysis(source, raw, model_used="test-model")
    assert len(result.confirmed_objectives) == 0
    assert len(result.unclear_requirements) == 1
    assert result.unclear_requirements[0].downgraded_from_confirmed is True
    assert result.verification_summary.downgraded_count == 1
    assert result.verification_summary.evidence_integrity_score == 0.0
