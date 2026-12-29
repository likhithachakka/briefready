import { describe, it } from "node:test";
import assert from "node:assert/strict";
import {
  buildBriefFromSections,
  formatClarificationQuestions,
  formatCompleteProjectBrief,
  formatConfirmedRequirements,
  formatDeliverablesChecklist,
  formatMissingDecisions,
  formatUnclearRequirements,
} from "./formatters.js";

const SAMPLE_ANALYSIS = {
  original_request: "Build a website to sell candles online. Make it modern. I will provide photos.",
  project_type: "E-commerce Development",
  project_overview: "Online store to sell candles.",
  confirmed_objectives: [
    {
      id: "obj-1",
      objective: "Sell candles online",
      evidence_quote: "sell candles online",
    },
  ],
  confirmed_requirements: [
    {
      id: "req-1",
      requirement: "Build a website",
      evidence_quote: "Build a website",
      explanation: "Explicitly requested by the client.",
    },
  ],
  unclear_requirements: [
    {
      id: "unc-1",
      term_or_phrase: "modern",
      evidence_quote: "modern",
      why_unclear: "Subjective visual style.",
      needs_clarification: "Share 2-3 reference websites.",
      downgraded_from_confirmed: false,
    },
    {
      id: "unc-2",
      term_or_phrase: "Stripe integration",
      evidence_quote: "use Stripe",
      why_unclear: "Quote not found verbatim.",
      needs_clarification: "Confirm payment provider.",
      downgraded_from_confirmed: true,
    },
  ],
  missing_decisions: [
    {
      id: "mis-1",
      decision_area: "Budget",
      status: "Not mentioned in the original request.",
      why_important: "Determines feasible scope.",
    },
  ],
  deliverables_checklist: [
    {
      id: "del-1",
      item: "Candle website",
      status: "Confirmed",
      linked_evidence_or_reason: "Build a website",
    },
    {
      id: "del-2",
      item: "Final visual design",
      status: "Requires Clarification",
      linked_evidence_or_reason: "Depends on clarifying 'modern'.",
    },
  ],
  clarification_questions: [
    {
      id: "q-1",
      priority: "High",
      question: "What is your target budget?",
      reason: "Budget is missing.",
      related_to: "Budget",
    },
    {
      id: "q-2",
      priority: "Medium",
      question: "Which websites match what you mean by modern?",
      reason: "Style is subjective.",
      related_to: "modern",
    },
  ],
  client_responsibilities: [
    {
      id: "resp-1",
      responsibility: "Provide photos",
      evidence_quote: "I will provide photos",
    },
  ],
  draft_project_brief: {
    project_overview: "Online store to sell candles.",
    confirmed_objectives: ['Sell candles online ("sell candles online")'],
    confirmed_requirements: ['Build a website ("Build a website")'],
    unclear_requirements: ["modern — Share 2-3 reference websites."],
    missing_decisions: ["Budget: Not mentioned in the original request."],
    expected_deliverables: [
      "[Confirmed] Candle website",
      "[Pending Clarification] Final visual design",
    ],
    client_responsibilities: ['Provide photos ("I will provide photos")'],
    pending_clarifications: ["[High] What is your target budget?"],
    scope_limitations: ["Unconfirmed items remain out of scope until agreed."],
  },
};

describe("BriefReady formatters", () => {
  it("formats confirmed objectives, requirements, and explicit responsibilities", () => {
    const text = formatConfirmedRequirements(
      SAMPLE_ANALYSIS.confirmed_objectives,
      SAMPLE_ANALYSIS.confirmed_requirements,
      SAMPLE_ANALYSIS.client_responsibilities
    );
    assert.match(text, /Sell candles online/);
    assert.match(text, /Build a website/);
    assert.match(text, /Explicit Client Responsibilities:/);
    assert.match(text, /Provide photos/);
  });

  it("formats unclear requirements and flags validator downgrades", () => {
    const text = formatUnclearRequirements(SAMPLE_ANALYSIS.unclear_requirements);
    assert.match(text, /modern/);
    assert.match(text, /\[Downgraded by Validator\]/);
  });

  it("formats missing decisions with canonical status", () => {
    const text = formatMissingDecisions(SAMPLE_ANALYSIS.missing_decisions);
    assert.match(text, /Budget — Not mentioned in the original request\./);
  });

  it("separates confirmed vs pending deliverables and reflects checkboxes", () => {
    const text = formatDeliverablesChecklist(SAMPLE_ANALYSIS.deliverables_checklist, {
      "del-1": true,
    });
    assert.match(text, /Confirmed Deliverables:/);
    assert.match(text, /- \[x\] Candle website/);
    assert.match(text, /Deliverables Requiring Clarification:/);
    assert.match(text, /- \[ \] Final visual design \(Pending clarification\)/);
  });

  it("formats prioritized clarification questions with related_to traceability tags", () => {
    const text = formatClarificationQuestions(SAMPLE_ANALYSIS.clarification_questions);
    assert.match(text, /High Priority:/);
    assert.match(text, /\[Addresses: Budget\]/);
    assert.match(text, /Medium Priority:/);
    assert.match(text, /\[Addresses: modern\]/);
  });

  it("formats complete 9-section project brief and preserves verbatim request", () => {
    const text = formatCompleteProjectBrief(SAMPLE_ANALYSIS);
    for (let i = 1; i <= 9; i += 1) {
      assert.match(text, new RegExp(`${i}\\. `));
    }
    assert.match(text, new RegExp(SAMPLE_ANALYSIS.original_request.replace(".", "\\.")));
  });

  it("syncs edited cards into draft brief while preserving overview and scope limitations", () => {
    const edited = {
      ...SAMPLE_ANALYSIS,
      confirmed_requirements: [
        {
          id: "req-1",
          requirement: "Build an e-commerce website",
          evidence_quote: "Build a website",
          explanation: "Edited by user.",
        },
      ],
      draft_project_brief: {
        ...SAMPLE_ANALYSIS.draft_project_brief,
        project_overview: "Custom edited overview.",
        scope_limitations: ["Custom scope limitation."],
      },
    };
    const rebuilt = buildBriefFromSections(edited);
    assert.equal(rebuilt.project_overview, "Custom edited overview.");
    assert.deepEqual(rebuilt.scope_limitations, ["Custom scope limitation."]);
    assert.deepEqual(rebuilt.confirmed_requirements, [
      'Build an e-commerce website ("Build a website")',
    ]);
    assert.deepEqual(rebuilt.pending_clarifications, [
      "[High] What is your target budget?",
      "[Medium] Which websites match what you mean by modern?",
    ]);
  });
});
