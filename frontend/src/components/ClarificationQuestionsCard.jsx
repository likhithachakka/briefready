import React from "react";
import { MessageSquareText } from "lucide-react";
import CopyButton from "./CopyButton";
import { formatClarificationQuestions } from "../utils/formatters";

const PRIORITY_STYLES = {
  High: {
    badge: "bg-rose-50 text-rose-800 border-rose-200",
    label: "High Priority",
    desc: "Resolve before committing to scope, cost, or timeline",
  },
  Medium: {
    badge: "bg-amber-50 text-amber-800 border-amber-200",
    label: "Medium Priority",
    desc: "Clarify design, workflow, content, or integrations",
  },
  Low: {
    badge: "bg-slate-100 text-slate-700 border-slate-200",
    label: "Low Priority",
    desc: "Helpful preferences and follow-up details",
  },
};

export default function ClarificationQuestionsCard({
  questions,
  onUpdateQuestion,
  onCopied,
}) {
  return (
    <section id="questions" className="surface-card p-5 sm:p-6 scroll-mt-20">
      <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-lg bg-slate-100 flex items-center justify-center">
            <MessageSquareText className="w-4 h-4 text-slate-700" />
          </div>
          <div>
            <h2 className="text-base font-bold text-slate-900">
              Questions for Client
            </h2>
            <p className="text-xs text-slate-500">
              Prioritized questions targeting the actual uncertainties in this brief
            </p>
          </div>
        </div>
        <CopyButton
          label="Copy Questions"
          getText={() => formatClarificationQuestions(questions)}
          onCopied={onCopied}
        />
      </div>

      {questions.length === 0 ? (
        <p className="text-sm text-slate-600 bg-slate-50 border border-slate-200 rounded-xl p-4">
          No clarification questions were generated.
        </p>
      ) : (
        <div className="space-y-5">
          {["High", "Medium", "Low"].map((priority) => {
            const group = questions.filter((q) => q.priority === priority);
            if (group.length === 0) return null;
            const style = PRIORITY_STYLES[priority];
            return (
              <div key={priority}>
                <div className="flex flex-wrap items-center gap-2 mb-2.5">
                  <span
                    className={`text-[11px] font-bold uppercase tracking-wider border rounded-full px-2.5 py-0.5 ${style.badge}`}
                  >
                    {style.label} ({group.length})
                  </span>
                  <span className="text-xs text-slate-500">{style.desc}</span>
                </div>

                <ul className="space-y-2">
                  {group.map((q) => (
                    <li
                      key={q.id}
                      className="rounded-xl border border-slate-200/90 bg-white p-3.5"
                    >
                      <textarea
                        rows={2}
                        value={q.question}
                        onChange={(e) =>
                          onUpdateQuestion(q.id, "question", e.target.value)
                        }
                        aria-label={`Edit ${priority} priority question`}
                        className="editable-input text-sm font-medium text-slate-900 resize-none"
                      />
                      <div className="flex flex-wrap items-center gap-2 px-2 mt-0.5">
                        {q.related_to && (
                          <span className="inline-block text-[11px] font-medium text-brand-700 bg-brand-50 border border-brand-100 rounded px-1.5 py-0.5">
                            Addresses: {q.related_to}
                          </span>
                        )}
                        <p className="text-xs text-slate-500">
                          Why ask: {q.reason}
                        </p>
                      </div>
                    </li>
                  ))}
                </ul>
              </div>
            );
          })}
        </div>
      )}
    </section>
  );
}
