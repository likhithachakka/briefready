import React from "react";
import { HelpCircle } from "lucide-react";
import CopyButton from "./CopyButton";
import { formatMissingDecisions } from "../utils/formatters";

export default function MissingDecisionsCard({ items, onUpdateItem, onCopied }) {
  return (
    <section id="missing" className="surface-card p-5 sm:p-6 scroll-mt-20">
      <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-lg bg-rose-50 border border-rose-200 flex items-center justify-center">
            <HelpCircle className="w-4 h-4 text-rose-700" />
          </div>
          <div>
            <h2 className="text-base font-bold text-slate-900">
              Missing Decisions
            </h2>
            <p className="text-xs text-slate-500">
              Important information omitted by the client — kept explicitly missing, never invented
            </p>
          </div>
        </div>
        <CopyButton
          label="Copy Missing"
          getText={() => formatMissingDecisions(items)}
          onCopied={onCopied}
        />
      </div>

      {items.length === 0 ? (
        <p className="text-sm text-slate-600 bg-slate-50 border border-slate-200 rounded-xl p-4">
          No critical missing decisions were identified.
        </p>
      ) : (
        <div className="grid sm:grid-cols-2 gap-3">
          {items.map((item) => (
            <div
              key={item.id}
              className="rounded-xl border border-slate-200/90 bg-slate-50/40 p-3.5"
            >
              <div className="flex items-start justify-between gap-2 mb-1">
                <input
                  type="text"
                  value={item.decision_area}
                  onChange={(e) =>
                    onUpdateItem(item.id, "decision_area", e.target.value)
                  }
                  aria-label="Edit missing decision area"
                  className="editable-input text-sm font-semibold"
                />
              </div>
              <span className="inline-block text-[11px] font-medium text-rose-800 bg-rose-50 border border-rose-200 rounded-md px-2 py-0.5 mx-2 mb-1.5">
                {item.status}
              </span>
              <textarea
                rows={2}
                value={item.why_important}
                onChange={(e) =>
                  onUpdateItem(item.id, "why_important", e.target.value)
                }
                aria-label="Edit why missing decision matters"
                className="editable-input text-xs text-slate-600 leading-relaxed resize-none"
              />
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
