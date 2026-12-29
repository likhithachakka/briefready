import React from "react";
import { CheckCircle2, Quote, UserCheck } from "lucide-react";
import CopyButton from "./CopyButton";
import { formatConfirmedRequirements } from "../utils/formatters";

export default function ConfirmedRequirementsCard({
  objectives,
  requirements,
  responsibilities,
  onUpdateRequirement,
  onUpdateObjective,
  onCopied,
}) {
  return (
    <section id="confirmed" className="surface-card p-5 sm:p-6 scroll-mt-20">
      <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-lg bg-emerald-50 border border-emerald-200 flex items-center justify-center">
            <CheckCircle2 className="w-4 h-4 text-emerald-700" />
          </div>
          <div>
            <h2 className="text-base font-bold text-slate-900">
              Confirmed Requirements
            </h2>
            <p className="text-xs text-slate-500">
              Explicitly supported by exact verbatim quotes from the client request
            </p>
          </div>
        </div>
        <CopyButton
          label="Copy Confirmed"
          getText={() =>
            formatConfirmedRequirements(objectives, requirements, responsibilities)
          }
          onCopied={onCopied}
        />
      </div>

      {objectives.length > 0 && (
        <div className="mb-5 pb-4 border-b border-slate-100">
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-2.5">
            Confirmed Objectives
          </h3>
          <ul className="space-y-2.5">
            {objectives.map((obj) => (
              <li
                key={obj.id}
                className="rounded-xl border border-emerald-200/70 bg-emerald-50/40 p-3"
              >
                <input
                  type="text"
                  value={obj.objective}
                  onChange={(e) => onUpdateObjective(obj.id, e.target.value)}
                  aria-label="Edit confirmed objective"
                  className="editable-input text-sm font-medium"
                />
                <div className="mt-1.5 px-2 flex items-start gap-1.5 text-xs font-mono text-emerald-900/90">
                  <Quote className="w-3.5 h-3.5 text-emerald-600 shrink-0 mt-0.5" />
                  <span>&ldquo;{obj.evidence_quote}&rdquo;</span>
                </div>
              </li>
            ))}
          </ul>
        </div>
      )}

      {requirements.length === 0 ? (
        <p className="text-sm text-slate-600 bg-slate-50 border border-slate-200 rounded-xl p-4">
          No requirements could be verified as explicitly confirmed. Review the Unclear Requirements and Missing Decisions below before accepting scope.
        </p>
      ) : (
        <ul className="space-y-3">
          {requirements.map((req, idx) => (
            <li
              key={req.id}
              className="rounded-xl border border-slate-200/90 bg-white p-4 hover:border-emerald-200 transition-colors"
            >
              <div className="flex items-start justify-between gap-2 mb-1.5">
                <div className="flex items-center gap-2 flex-1 min-w-0">
                  <span className="text-xs font-mono font-semibold text-emerald-800 bg-emerald-50 border border-emerald-200 rounded px-1.5 py-0.5 shrink-0">
                    #{idx + 1}
                  </span>
                  <input
                    type="text"
                    value={req.requirement}
                    onChange={(e) =>
                      onUpdateRequirement(req.id, "requirement", e.target.value)
                    }
                    aria-label={`Edit confirmed requirement ${idx + 1}`}
                    className="editable-input text-sm font-semibold"
                  />
                </div>
                <span
                  className="text-[11px] font-semibold text-emerald-700 bg-emerald-50 border border-emerald-200 rounded-full px-2 py-0.5 shrink-0"
                  title={
                    req.match_type
                      ? `Evidence quote verification method: ${req.match_type}`
                      : "Verbatim quote verified"
                  }
                >
                  {req.match_type === "normalized"
                    ? "Verified (Normalized)"
                    : req.match_type === "case_insensitive"
                      ? "Verified (Case Match)"
                      : "Quote Verified"}
                </span>
              </div>

              <div className="evidence-quote my-2 flex items-start gap-2">
                <Quote className="w-3.5 h-3.5 text-emerald-600 shrink-0 mt-0.5" />
                <span>&ldquo;{req.evidence_quote}&rdquo;</span>
              </div>

              <textarea
                rows={2}
                value={req.explanation}
                onChange={(e) =>
                  onUpdateRequirement(req.id, "explanation", e.target.value)
                }
                aria-label={`Edit explanation for requirement ${idx + 1}`}
                className="editable-input text-xs text-slate-600 leading-relaxed resize-none"
              />
            </li>
          ))}
        </ul>
      )}

      {responsibilities.length > 0 && (
        <div className="mt-5 pt-4 border-t border-slate-100">
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-2.5 flex items-center gap-1.5">
            <UserCheck className="w-3.5 h-3.5 text-emerald-700" />
            Explicit Client Responsibilities
          </h3>
          <ul className="space-y-2">
            {responsibilities.map((r) => (
              <li
                key={r.id}
                className="rounded-lg bg-slate-50 border border-slate-200/80 px-3 py-2 text-sm text-slate-800"
              >
                <div className="font-medium">{r.responsibility}</div>
                <div className="text-xs font-mono text-slate-600 mt-0.5">
                  &ldquo;{r.evidence_quote}&rdquo;
                </div>
              </li>
            ))}
          </ul>
        </div>
      )}
    </section>
  );
}
