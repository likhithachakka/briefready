import React from "react";
import { AlertTriangle, Quote, ShieldAlert } from "lucide-react";
import CopyButton from "./CopyButton";
import { formatUnclearRequirements } from "../utils/formatters";

export default function UnclearRequirementsCard({ items, onUpdateItem, onCopied }) {
  return (
    <section id="unclear" className="surface-card p-5 sm:p-6 scroll-mt-20">
      <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-lg bg-amber-50 border border-amber-200 flex items-center justify-center">
            <AlertTriangle className="w-4 h-4 text-amber-700" />
          </div>
          <div>
            <h2 className="text-base font-bold text-slate-900">
              Unclear Requirements
            </h2>
            <p className="text-xs text-slate-500">
              Ambiguous or subjective phrasing open to multiple interpretations
            </p>
          </div>
        </div>
        <CopyButton
          label="Copy Unclear"
          getText={() => formatUnclearRequirements(items)}
          onCopied={onCopied}
        />
      </div>

      {items.length === 0 ? (
        <p className="text-sm text-slate-600 bg-slate-50 border border-slate-200 rounded-xl p-4">
          No ambiguous statements were flagged in this request.
        </p>
      ) : (
        <ul className="space-y-3">
          {items.map((item) => {
            const isDowngraded = Boolean(item.downgraded_from_confirmed);
            return (
              <li
                key={item.id}
                className={`rounded-xl border p-4 ${
                  isDowngraded
                    ? "border-orange-200 bg-orange-50/40"
                    : "border-amber-200/80 bg-amber-50/25"
                }`}
              >
                <div className="flex flex-wrap items-center justify-between gap-2 mb-2">
                  <input
                    type="text"
                    value={item.term_or_phrase}
                    onChange={(e) =>
                      onUpdateItem(item.id, "term_or_phrase", e.target.value)
                    }
                    aria-label="Edit unclear phrase"
                    className="editable-input text-sm font-semibold max-w-md"
                  />
                  {isDowngraded ? (
                    <span className="inline-flex items-center gap-1 text-[11px] font-semibold text-orange-800 bg-orange-100 border border-orange-200 rounded-full px-2 py-0.5">
                      <ShieldAlert className="w-3 h-3" />
                      Downgraded by Validator
                    </span>
                  ) : (
                    <span className="text-[11px] font-semibold text-amber-800 bg-amber-100/80 border border-amber-200 rounded-full px-2 py-0.5">
                      Ambiguous
                    </span>
                  )}
                </div>

                <div className="evidence-quote my-2 flex items-start gap-2">
                  <Quote
                    className={`w-3.5 h-3.5 shrink-0 mt-0.5 ${
                      isDowngraded ? "text-orange-600" : "text-amber-600"
                    }`}
                  />
                  <span>&ldquo;{item.evidence_quote}&rdquo;</span>
                </div>

                {item.verification_note && (
                  <p className="text-xs text-orange-900 bg-orange-100/70 border border-orange-200 rounded-lg px-2.5 py-1.5 mb-2.5">
                    {item.verification_note}
                  </p>
                )}

                <div className="grid sm:grid-cols-2 gap-3 mt-2">
                  <div>
                    <span className="block text-[11px] font-semibold uppercase tracking-wide text-slate-500 px-2 mb-0.5">
                      Why it is unclear
                    </span>
                    <textarea
                      rows={2}
                      value={item.why_unclear}
                      onChange={(e) =>
                        onUpdateItem(item.id, "why_unclear", e.target.value)
                      }
                      aria-label="Edit why requirement is unclear"
                      className="editable-input text-xs text-slate-700 leading-relaxed resize-none"
                    />
                  </div>
                  <div>
                    <span className="block text-[11px] font-semibold uppercase tracking-wide text-slate-500 px-2 mb-0.5">
                      What needs clarification
                    </span>
                    <textarea
                      rows={2}
                      value={item.needs_clarification}
                      onChange={(e) =>
                        onUpdateItem(
                          item.id,
                          "needs_clarification",
                          e.target.value
                        )
                      }
                      aria-label="Edit what needs clarification"
                      className="editable-input text-xs text-slate-700 leading-relaxed resize-none"
                    />
                  </div>
                </div>
              </li>
            );
          })}
        </ul>
      )}
    </section>
  );
}
