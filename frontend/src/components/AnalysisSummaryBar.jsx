import React, { useState } from "react";
import { ShieldCheck, ChevronDown, AlertTriangle } from "lucide-react";

export default function AnalysisSummaryBar({ analysis }) {
  const [showAudit, setShowAudit] = useState(false);
  const vs = analysis.verification_summary;
  const perfect = vs.downgraded_count === 0 && vs.deliverables_reclassified_count === 0;

  return (
    <section className="surface-card p-5 sm:p-6 animate-fade-up">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div className="space-y-1">
          <div className="flex flex-wrap items-center gap-2">
            <span className="text-xs font-semibold uppercase tracking-wider text-brand-700 bg-brand-50 border border-brand-100 rounded-md px-2 py-0.5">
              {analysis.project_type}
            </span>
            <span
              className={`inline-flex items-center gap-1 text-xs font-semibold rounded-md px-2 py-0.5 border ${
                vs.total_confirmed_checked === 0
                  ? "text-slate-700 bg-slate-100 border-slate-200"
                  : perfect
                    ? "text-emerald-800 bg-emerald-50 border-emerald-200"
                    : "text-amber-900 bg-amber-50 border-amber-200"
              }`}
            >
              {perfect && vs.total_confirmed_checked > 0 ? (
                <ShieldCheck className="w-3.5 h-3.5" />
              ) : vs.total_confirmed_checked === 0 ? (
                <ShieldCheck className="w-3.5 h-3.5 text-slate-500" />
              ) : (
                <AlertTriangle className="w-3.5 h-3.5" />
              )}
              {vs.total_confirmed_checked === 0
                ? "Quote Check: No confirmed claims to verify"
                : `Quote Integrity: ${vs.evidence_integrity_score}% (${vs.verified_confirmed_count}/${vs.total_confirmed_checked} verified)`}
            </span>
          </div>
          <p className="text-sm text-slate-600 max-w-2xl leading-relaxed">
            {analysis.project_overview}
          </p>
        </div>

        <button
          type="button"
          onClick={() => setShowAudit((v) => !v)}
          className="inline-flex items-center gap-1.5 text-xs font-medium text-slate-600 hover:text-slate-900 border border-slate-200 rounded-lg px-3 py-1.5 transition-colors"
          aria-expanded={showAudit}
        >
          Validation Audit
          <ChevronDown
            className={`w-3.5 h-3.5 transition-transform ${showAudit ? "rotate-180" : ""}`}
          />
        </button>
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mt-5 pt-4 border-t border-slate-100">
        <a
          href="#confirmed"
          className="rounded-xl bg-emerald-50/70 border border-emerald-200/70 px-3.5 py-2.5 hover:bg-emerald-50 transition-colors"
        >
          <div className="text-xl font-bold text-emerald-900">
            {analysis.confirmed_requirements.length}
          </div>
          <div className="text-xs font-medium text-emerald-800">Confirmed</div>
        </a>
        <a
          href="#unclear"
          className="rounded-xl bg-amber-50/70 border border-amber-200/70 px-3.5 py-2.5 hover:bg-amber-50 transition-colors"
        >
          <div className="text-xl font-bold text-amber-900">
            {analysis.unclear_requirements.length}
          </div>
          <div className="text-xs font-medium text-amber-800">Unclear</div>
        </a>
        <a
          href="#missing"
          className="rounded-xl bg-rose-50/70 border border-rose-200/70 px-3.5 py-2.5 hover:bg-rose-50 transition-colors"
        >
          <div className="text-xl font-bold text-rose-900">
            {analysis.missing_decisions.length}
          </div>
          <div className="text-xs font-medium text-rose-800">Missing Decisions</div>
        </a>
        <a
          href="#questions"
          className="rounded-xl bg-slate-50 border border-slate-200/80 px-3.5 py-2.5 hover:bg-slate-100/70 transition-colors"
        >
          <div className="text-xl font-bold text-slate-900">
            {analysis.clarification_questions.length}
          </div>
          <div className="text-xs font-medium text-slate-600">Questions</div>
        </a>
      </div>

      {showAudit && (
        <div className="mt-4 pt-4 border-t border-slate-100 text-xs text-slate-600 space-y-1.5">
          <div className="font-semibold text-slate-800 mb-1">
            Automated Verification Checks ({vs.model_used}
            {vs.repaired_json ? " • JSON auto-repaired" : ""})
          </div>
          {vs.checks_performed.map((check) => (
            <div key={check} className="flex items-start gap-2">
              <ShieldCheck className="w-3.5 h-3.5 text-emerald-600 shrink-0 mt-0.5" />
              <span>{check}</span>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
