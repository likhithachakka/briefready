"""Pydantic schemas for BriefReady API requests, Gemini structured output,
and the validated Evidence-First response sent to the frontend.

Two separate response models are intentionally used:
1. GeminiBriefAnalysis — the clean schema given to Google Gemini's structured
   JSON output mode.
2. BriefAnalysisResponse — the final validated response returned to the client
   after deterministic Python exact-quote and consistency checks run.
"""

from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, Field, field_validator


PriorityLevel = Literal["High", "Medium", "Low"]
DeliverableStatus = Literal["Confirmed", "Requires Clarification"]


# ---------------------------------------------------------------------------
# Request schema
# ---------------------------------------------------------------------------


class AnalyzeRequest(BaseModel):
    """Input payload submitted by the freelancer."""

    client_message: str = Field(
        ...,
        description="The raw, unmodified client project request.",
    )

    @field_validator("client_message")
    @classmethod
    def reject_null_bytes(cls, value: str) -> str:
        if "\x00" in value:
            raise ValueError("Client request must contain plain text without null bytes.")
        return value


# ---------------------------------------------------------------------------
# Gemini structured output schema (no server-computed verification fields)
# ---------------------------------------------------------------------------


class RawObjective(BaseModel):
    objective: str = Field(
        ..., description="An explicit goal or objective stated by the client."
    )
    evidence_quote: str = Field(
        ...,
        description="Exact verbatim substring copied from the client request.",
    )


class RawConfirmedRequirement(BaseModel):
    requirement: str = Field(
        ...,
        description="Concise statement of a requirement explicitly supported by the client's wording.",
    )
    evidence_quote: str = Field(
        ...,
        description="Exact verbatim substring copied from the client request proving this requirement.",
    )
    explanation: str = Field(
        ...,
        description="Short explanation of what the client explicitly requested without adding assumptions.",
    )


class RawUnclearRequirement(BaseModel):
    term_or_phrase: str = Field(
        ...,
        description="Short label for the ambiguous, subjective, or open-ended requirement.",
    )
    evidence_quote: str = Field(
        ...,
        description="Exact verbatim substring copied from the client request that is vague or ambiguous.",
    )
    why_unclear: str = Field(
        ...,
        description="Why this phrase is subjective, incomplete, or open to multiple interpretations.",
    )
    needs_clarification: str = Field(
        ...,
        description="What concrete decision or detail the client must clarify.",
    )


class RawMissingDecision(BaseModel):
    decision_area: str = Field(
        ...,
        description="Important project decision not provided by the client (e.g., Target audience, Budget, Timeline).",
    )
    status: str = Field(
        ...,
        description="Must state: Not mentioned in the original request.",
    )
    why_important: str = Field(
        ...,
        description="Short explanation of why this missing decision matters for scope, cost, or execution.",
    )


class RawDeliverable(BaseModel):
    item: str = Field(
        ...,
        description="Specific, actionable deliverable derived strictly from the brief.",
    )
    status: DeliverableStatus = Field(
        ...,
        description="Confirmed only if explicitly requested; otherwise Requires Clarification.",
    )
    linked_evidence_or_reason: str = Field(
        ...,
        description="For Confirmed items, exact quote from the client request. For Requires Clarification items, why clarification is needed.",
    )


class RawClarificationQuestion(BaseModel):
    priority: PriorityLevel = Field(
        ..., description="High, Medium, or Low priority before starting work."
    )
    question: str = Field(
        ...,
        description="Clear, polite, specific question for the freelancer to ask the client.",
    )
    reason: str = Field(
        ...,
        description="Specific ambiguity or missing decision in this request that triggered the question.",
    )
    related_to: str | None = Field(
        default=None,
        description="Short label of the specific unclear phrase or missing decision this question addresses.",
    )


class RawClientResponsibility(BaseModel):
    responsibility: str = Field(
        ...,
        description="A task, asset, or action the client explicitly agreed to provide.",
    )
    evidence_quote: str = Field(
        ...,
        description="Exact verbatim substring copied from the client request establishing this responsibility.",
    )


class RawDraftProjectBrief(BaseModel):
    project_overview: str = Field(
        ...,
        description="Neutral factual overview grounded only in the client's original request.",
    )
    confirmed_objectives: list[str] = Field(
        default_factory=list,
        description="Bullet points of confirmed objectives only.",
    )
    confirmed_requirements: list[str] = Field(
        default_factory=list,
        description="Bullet points of explicitly confirmed requirements only.",
    )
    unclear_requirements: list[str] = Field(
        default_factory=list,
        description="Bullet points of ambiguous wording needing definition.",
    )
    missing_decisions: list[str] = Field(
        default_factory=list,
        description="Bullet points of decisions explicitly marked as not mentioned / to be confirmed.",
    )
    expected_deliverables: list[str] = Field(
        default_factory=list,
        description="Deliverables clearly prefixed as [Confirmed] or [Pending Clarification].",
    )
    client_responsibilities: list[str] = Field(
        default_factory=list,
        description="Only responsibilities explicitly stated by the client; leave empty if none were stated.",
    )
    pending_clarifications: list[str] = Field(
        default_factory=list,
        description="High-level summary of open questions to resolve before kickoff.",
    )
    scope_limitations: list[str] = Field(
        default_factory=list,
        description="Important scope boundaries noting that unconfirmed items and unmentioned features are excluded until agreed in writing.",
    )


class GeminiBriefAnalysis(BaseModel):
    """Structured JSON schema returned directly by Google Gemini."""

    project_type: str = Field(
        ...,
        description=(
            "Best-matching freelance project category, e.g.: "
            "Website Development, Mobile Application Development, E-commerce Development, "
            "UI/UX Design, Graphic Design, Video Editing, Digital Marketing, "
            "Content Creation, SEO Project, Automation and No-Code, or General / Multi-Discipline."
        ),
    )
    project_overview: str = Field(
        ...,
        description="2-3 sentence factual summary based strictly on the client's request without inventing details.",
    )
    confirmed_objectives: list[RawObjective] = Field(
        default_factory=list,
        description="Explicit goals or objectives stated verbatim in the request.",
    )
    confirmed_requirements: list[RawConfirmedRequirement] = Field(
        default_factory=list,
        description="Only requirements explicitly supported by exact quotes in the client message.",
    )
    unclear_requirements: list[RawUnclearRequirement] = Field(
        default_factory=list,
        description="Vague, subjective, or ambiguous statements requiring client clarification.",
    )
    missing_decisions: list[RawMissingDecision] = Field(
        default_factory=list,
        description="Important project decisions absent from the request. Do NOT invent answers.",
    )
    deliverables_checklist: list[RawDeliverable] = Field(
        default_factory=list,
        description="Actionable deliverables separated into Confirmed and Requires Clarification.",
    )
    clarification_questions: list[RawClarificationQuestion] = Field(
        default_factory=list,
        description="Specific questions prioritized as High, Medium, or Low.",
    )
    client_responsibilities: list[RawClientResponsibility] = Field(
        default_factory=list,
        description="ONLY responsibilities explicitly mentioned by the client. Empty list if none stated.",
    )
    draft_project_brief: RawDraftProjectBrief


# ---------------------------------------------------------------------------
# Final validated response schema returned by FastAPI
# ---------------------------------------------------------------------------


QuoteMatchType = Literal["exact", "normalized", "case_insensitive", "unmatched"]


class ValidatedObjective(BaseModel):
    id: str
    objective: str
    evidence_quote: str
    evidence_verified: bool
    match_type: QuoteMatchType | None = None


class ValidatedConfirmedRequirement(BaseModel):
    id: str
    requirement: str
    evidence_quote: str
    explanation: str
    evidence_verified: bool = True
    match_type: QuoteMatchType | None = None


class ValidatedUnclearRequirement(BaseModel):
    id: str
    term_or_phrase: str
    evidence_quote: str
    why_unclear: str
    needs_clarification: str
    evidence_verified: bool = True
    downgraded_from_confirmed: bool = False
    verification_note: str | None = None


class ValidatedMissingDecision(BaseModel):
    id: str
    decision_area: str
    status: str = "Not mentioned in the original request."
    why_important: str


class ValidatedDeliverable(BaseModel):
    id: str
    item: str
    status: DeliverableStatus
    linked_evidence_or_reason: str
    reclassified_by_validator: bool = False
    verification_note: str | None = None


class ValidatedClarificationQuestion(BaseModel):
    id: str
    priority: PriorityLevel
    question: str
    reason: str
    related_to: str | None = None


class ValidatedClientResponsibility(BaseModel):
    id: str
    responsibility: str
    evidence_quote: str
    evidence_verified: bool
    match_type: QuoteMatchType | None = None


class VerificationSummary(BaseModel):
    total_confirmed_checked: int
    verified_confirmed_count: int
    downgraded_count: int
    verified_unclear_count: int
    deliverables_reclassified_count: int
    evidence_integrity_score: float
    checks_performed: list[str]
    model_used: str
    repaired_json: bool = False


class BriefAnalysisResponse(BaseModel):
    """Complete verified analysis returned by POST /api/analyze."""

    original_request: str
    project_type: str
    project_overview: str
    confirmed_objectives: list[ValidatedObjective]
    confirmed_requirements: list[ValidatedConfirmedRequirement]
    unclear_requirements: list[ValidatedUnclearRequirement]
    missing_decisions: list[ValidatedMissingDecision]
    deliverables_checklist: list[ValidatedDeliverable]
    clarification_questions: list[ValidatedClarificationQuestion]
    client_responsibilities: list[ValidatedClientResponsibility]
    draft_project_brief: RawDraftProjectBrief
    verification_summary: VerificationSummary


class ErrorResponse(BaseModel):
    """User-friendly error payload (never contains stack traces or secrets)."""

    error: str
    code: str
    detail: str | None = None
