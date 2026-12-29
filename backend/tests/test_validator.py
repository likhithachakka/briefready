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

    # Questions remain sorted High -> Medium -> Low (includes auto-added baseline questions)
    rank = {"High": 0, "Medium": 1, "Low": 2}
    priorities = [q.priority for q in result.clarification_questions]
    assert priorities == sorted(priorities, key=lambda p: rank[p])
    q_texts = [q.question for q in result.clarification_questions]
    assert "What is your target budget?" in q_texts
    assert "How many products at launch?" in q_texts
    assert "Do you want a favicon?" in q_texts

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


def test_core_missing_decisions_added_when_omitted():
    source = "Build a website to sell handmade pottery online."
    raw = GeminiBriefAnalysis(
        project_type="E-commerce Development",
        project_overview="Online pottery store.",
        confirmed_objectives=[],
        confirmed_requirements=[],
        unclear_requirements=[],
        missing_decisions=[],  # LLM omitted all missing decisions!
        deliverables_checklist=[],
        clarification_questions=[],
        client_responsibilities=[],
        draft_project_brief=_base_brief(),
    )
    result = validate_and_enrich_analysis(source, raw, model_used="test-model")
    areas = {m.decision_area for m in result.missing_decisions}
    assert "Budget" in areas
    assert "Timeline / Deadline" in areas
    assert "Target Audience" in areas
    assert "Design References / Brand Guidelines" in areas
    assert "Content / Asset Responsibility" in areas
    assert "Platform / Device Scope" in areas
    assert all(
        m.status == "Not mentioned in the original request."
        for m in result.missing_decisions
    )


def test_core_missing_decisions_respect_explicit_mentions_and_avoid_duplicates():
    source = (
        "Build an iOS and Android app for students in 6 weeks with a budget of $3,000. "
        "We will provide all content and follow our brand guidelines."
    )
    raw = GeminiBriefAnalysis(
        project_type="Mobile Application Development",
        project_overview="Student mobile app.",
        confirmed_objectives=[],
        confirmed_requirements=[],
        unclear_requirements=[],
        missing_decisions=[],
        deliverables_checklist=[],
        clarification_questions=[],
        client_responsibilities=[],
        draft_project_brief=_base_brief(),
    )
    result = validate_and_enrich_analysis(source, raw, model_used="test-model")
    # Every universal + platform area was explicitly stated in the request
    assert result.missing_decisions == []

    # Duplicate check when LLM already reported budget/deadline using variant names
    source2 = "Create a graphic poster for my shop."
    raw2 = GeminiBriefAnalysis(
        project_type="Graphic Design",
        project_overview="Poster design.",
        confirmed_objectives=[],
        confirmed_requirements=[],
        unclear_requirements=[],
        missing_decisions=[
            RawMissingDecision(
                decision_area="Project budget and fee",
                status="Not mentioned in the original request.",
                why_important="Determines scope.",
            ),
            RawMissingDecision(
                decision_area="Target launch date",
                status="Not mentioned in the original request.",
                why_important="Determines schedule.",
            ),
        ],
        deliverables_checklist=[],
        clarification_questions=[],
        client_responsibilities=[],
        draft_project_brief=_base_brief(),
    )
    result2 = validate_and_enrich_analysis(source2, raw2, model_used="test-model")
    area_names = [m.decision_area.lower() for m in result2.missing_decisions]
    assert sum("budget" in a for a in area_names) == 1
    assert sum(("launch date" in a or "deadline" in a) for a in area_names) == 1
    # Graphic Design should NOT add software-only Platform / Device Scope
    assert not any("platform" in a for a in area_names)


def test_verify_quote_match_types_and_trivial_rejections():
    from app.validator import verify_quote_match

    source = "Build a UI for SEO campaigns\nwith online   payments and UX audits."
    assert verify_quote_match("online   payments", source) == "exact"
    assert verify_quote_match("SEO campaigns with online payments", source) == "normalized"
    assert verify_quote_match("Online Payments", source) == "case_insensitive"
    assert verify_quote_match("UI", source) == "exact"
    assert verify_quote_match("UX", source) == "exact"
    # Reject trivial/punctuation/stopword/2-char non-acronyms
    assert verify_quote_match("to", source) == "unmatched"
    assert verify_quote_match("in", source) == "unmatched"
    assert verify_quote_match("the", source) == "unmatched"
    assert verify_quote_match("with", source) == "unmatched"
    assert verify_quote_match("...", source) == "unmatched"
    assert verify_quote_match("Stripe gateway", source) == "unmatched"


def test_confirmed_unclear_collision_overlap_dedup_and_strict_deliverable():
    source = "Build a simple portfolio website with modern design and contact form."
    raw = GeminiBriefAnalysis(
        project_type="Website Development",
        project_overview="Simple portfolio website.",
        confirmed_objectives=[],
        confirmed_requirements=[
            RawConfirmedRequirement(
                requirement="Contact form",
                evidence_quote="contact form",
                explanation="Explicitly requested.",
            ),
            # Exact duplicate -> should be removed
            RawConfirmedRequirement(
                requirement="Contact form",
                evidence_quote="contact form",
                explanation="Duplicate entry.",
            ),
            # Exact collision with unclear -> must downgrade per Rule 6
            RawConfirmedRequirement(
                requirement="Modern design",
                evidence_quote="modern design",
                explanation="Conflicting classification.",
            ),
            # Non-identical substring overlap with 'simple' -> stays verified + overlap note
            RawConfirmedRequirement(
                requirement="Portfolio website",
                evidence_quote="simple portfolio website",
                explanation="Core site requested.",
            ),
        ],
        unclear_requirements=[
            RawUnclearRequirement(
                term_or_phrase="Modern design",
                evidence_quote="modern design",
                why_unclear="Subjective style.",
                needs_clarification="Provide visual references.",
            ),
            RawUnclearRequirement(
                term_or_phrase="Simple",
                evidence_quote="simple",
                why_unclear="Scope is undefined.",
                needs_clarification="Specify number of pages.",
            ),
        ],
        missing_decisions=[],
        deliverables_checklist=[
            # Legitimately backed by exact quote
            RawDeliverable(
                item="Contact form",
                status="Confirmed",
                linked_evidence_or_reason="contact form",
            ),
            # Weak non-verbatim reason containing 'contact form' -> MUST reclassify
            RawDeliverable(
                item="CRM sync for contact form leads",
                status="Confirmed",
                linked_evidence_or_reason="Sync leads from the contact form to HubSpot",
            ),
            # Backed only by unclear phrase 'modern design' -> MUST reclassify
            RawDeliverable(
                item="Modern UI kit",
                status="Confirmed",
                linked_evidence_or_reason="modern design",
            ),
        ],
        clarification_questions=[],
        client_responsibilities=[],
        draft_project_brief=_base_brief(),
    )

    result = validate_and_enrich_analysis(source, raw, model_used="test-model")
    assert [r.requirement for r in result.confirmed_requirements] == [
        "Contact form",
        "Portfolio website",
    ]
    assert result.confirmed_requirements[0].match_type == "exact"

    downgraded = [u for u in result.unclear_requirements if u.downgraded_from_confirmed]
    assert len(downgraded) == 1
    assert downgraded[0].evidence_quote == "modern design"

    assert [d.status for d in result.deliverables_checklist] == [
        "Confirmed",
        "Requires Clarification",
        "Requires Clarification",
    ]
    assert result.verification_summary.deliverables_reclassified_count == 2
    checks_text = " | ".join(result.verification_summary.checks_performed)
    assert "Removed 1 duplicate confirmed requirement" in checks_text
    assert 'Overlap note: Confirmed quote "simple portfolio website" also contains ambiguous phrase "simple".' in checks_text


def test_question_traceability_and_missing_coverage():
    source = "Create an attractive website for my bakery."
    raw = GeminiBriefAnalysis(
        project_type="Website Development",
        project_overview="Website for a bakery.",
        confirmed_objectives=[],
        confirmed_requirements=[],
        unclear_requirements=[
            RawUnclearRequirement(
                term_or_phrase="attractive",
                evidence_quote="attractive",
                why_unclear="Subjective design term.",
                needs_clarification="Ask for visual references.",
            )
        ],
        missing_decisions=[],
        deliverables_checklist=[],
        clarification_questions=[
            RawClarificationQuestion(
                priority="Medium",
                question="What visual examples match what you mean by 'attractive'?",
                reason="Design preference is ambiguous.",
            ),
            RawClarificationQuestion(
                priority="High",
                question="What is your preferred budget range?",
                reason="Budget is absent.",
                related_to="Budget",
            ),
        ],
        client_responsibilities=[],
        draft_project_brief=_base_brief(),
    )

    result = validate_and_enrich_analysis(source, raw, model_used="test-model")
    # LLM's explicit related_to preserved
    budget_qs = [q for q in result.clarification_questions if q.related_to == "Budget"]
    assert len(budget_qs) == 1  # No duplicate budget question added!

    # Missing related_to inferred deterministically from unclear phrase
    attractive_qs = [q for q in result.clarification_questions if q.related_to == "attractive"]
    assert len(attractive_qs) == 1

    # Uncovered core baseline decisions (like Timeline / Deadline and Platform / Device Scope) get targeted questions
    timeline_qs = [q for q in result.clarification_questions if q.related_to == "Timeline / Deadline"]
    platform_qs = [q for q in result.clarification_questions if q.related_to == "Platform / Device Scope"]
    assert len(timeline_qs) == 1 and timeline_qs[0].priority == "High"
    assert len(platform_qs) == 1 and platform_qs[0].priority == "High"

    # Priorities remain strictly ordered High -> Medium -> Low
    priorities = [q.priority for q in result.clarification_questions]
    rank = {"High": 0, "Medium": 1, "Low": 2}
    assert priorities == sorted(priorities, key=lambda p: rank[p])
