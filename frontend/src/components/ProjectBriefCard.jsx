import React from "react";
import { FileCheck2, RefreshCw } from "lucide-react";
import CopyButton from "./CopyButton";
import { formatCompleteProjectBrief } from "../utils/formatters";

const LIST_SECTIONS = [
  { key: "confirmed_objectives", title: "2. Confirmed Objectives", empty: "No explicit objectives established verbatim." },
  { key: "confirmed_requirements", title: "3. Confirmed Requirements", empty: "No confirmed requirements verified yet." },
  { key: "unclear_requirements", title: "4. Unclear Requirements", empty: "None flagged." },
  { key: "missing_decisions", title: "5. Missing Decisions", empty: "None flagged." },
  { key: "expected_deliverables", title: "6. Expected Deliverables", empty: "None listed yet." },
  { key: "client_responsibilities", title: "7. Client Responsibilities", empty: "Not specified in the original client request." },
  { key: "pending_clarifications", title: "8. Pending Clarifications", empty: "None pending." },
  { key: "scope_limitations", title: "9. Project Scope Limitations", empty: "Only confirmed items are included until agreed in writing." },
];

export default function ProjectBriefCard({
  analysis,
  onUpdateOverview,
  onUpdateListSection,
  onSyncFromCards,
  onCopied,
}) {
  const brief = analysis.draft_project_brief;

  return (
    <section id="brief" className="surface-card p-5 sm:p-6 scroll-mt-20 border-brand-200/80">
      <div className="flex flex-wrap items-center justify-between gap-3 mb-4 pb-4 border-b border-slate-100">
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-lg bg-brand-700 flex items-center justify-center">
            <FileCheck2 className="w-4 h-4 text-white" />
          </div>
          <div>
            <h2 className="text-base font-bold text-slate-900">
              Final Structured Project Brief
            </h2>
            <p className="text-xs text-slate-500">
              Editable draft separating confirmed facts from pending items — review before sending
            </p>
          </div>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          {onSyncFromCards && (
            <button
              id="sync-brief-btn"
              type="button"
              onClick={onSyncFromCards}
              className="inline-flex items-center gap-1.5 text-xs font-medium text-slate-700 bg-white border border-slate-200 hover:border-slate-300 hover:bg-slate-50 rounded-lg px-3 py-2 transition-colors"
              title="Rebuild sections 2–8 from your current edits above"
            >
              <RefreshCw className="w-3.5 h-3.5" />
              Sync from edited cards
            </button>
          )}
          <CopyButton
            id="copy-complete-brief-btn"
            label="Copy Complete Brief"
            variant="primary"
            size="md"
            getText={() => formatCompleteProjectBrief(analysis)}
            onCopied={onCopied}
          />
        </div>
      </div>

      <div className="space-y-4">
        <div className="rounded-xl border border-slate-200/90 bg-slate-50/40 p-4">
          <div className="flex items-center justify-between mb-1.5">
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700">
              1. Project Overview
            </h3>
            <CopyButton
              label="Copy"
              variant="ghost"
              getText={() => brief.project_overview}
              onCopied={onCopied}
            />
          </div>
          <textarea
            rows={3}
            value={brief.project_overview}
            onChange={(e) => onUpdateOverview(e.target.value)}
            aria-label="Edit project overview"
            className="w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm leading-relaxed text-slate-800 focus:border-brand-600 focus:outline-none focus:ring-2 focus:ring-brand-100 resize-y"
          />
        </div>

        <div className="grid md:grid-cols-2 gap-4">
          {LIST_SECTIONS.map(({ key, title, empty }) => {
            const lines = brief[key] || [];
            const textValue = lines.join("\n");
            return (
              <div
                key={key}
                className="rounded-xl border border-slate-200/90 bg-slate-50/40 p-4 flex flex-col"
              >
                <div className="flex items-center justify-between gap-2 mb-1.5">
                  <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700">
                    {title}
                  </h3>
                  <CopyButton
                    label="Copy"
                    variant="ghost"
                    getText={() => {
                      const nonEmpty = lines.map((l) => l.trim()).filter(Boolean);
                      return nonEmpty.length > 0
                        ? `${title}\n${nonEmpty.map((l) => `- ${l}`).join("\n")}`
                        : `${title}\n- ${empty}`;
                    }}
                    onCopied={onCopied}
                  />
                </div>
                <textarea
                  rows={Math.min(Math.max(lines.length + 1, 3), 7)}
                  value={textValue}
                  placeholder={empty}
                  onChange={(e) =>
                    onUpdateListSection(
                      key,
                      e.target.value.split("\n").map((s) => s.trimStart())
                    )
                  }
                  aria-label={`Edit ${title}`}
                  className="w-full flex-1 rounded-lg border border-slate-200 bg-white px-3 py-2 text-[13px] leading-relaxed text-slate-800 placeholder:text-slate-400 focus:border-brand-600 focus:outline-none focus:ring-2 focus:ring-brand-100 resize-y"
                />
                <span className="text-[11px] text-slate-400 mt-1">
                  One item per line • editable
                </span>
              </div>
            );
          })}
        </div>
      </div>

      <div className="mt-5 pt-4 border-t border-slate-100 flex flex-wrap items-center justify-between gap-3">
        <p className="text-xs text-slate-500">
          Draft note: Confirm all pending clarifications in writing with the client before starting work.
        </p>
        <CopyButton
          label="Copy Complete Brief"
          variant="primary"
          size="md"
          getText={() => formatCompleteProjectBrief(analysis)}
          onCopied={onCopied}
        />
      </div>
    </section>
  );
}
