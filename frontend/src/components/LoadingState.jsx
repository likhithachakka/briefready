import React, { useEffect, useState } from "react";
import { Loader2, CheckCircle2 } from "lucide-react";

const STEPS = [
  "Submitting raw client request securely to backend",
  "Analyzing requirements, ambiguity, and gaps with Gemini",
  "Verifying exact evidence quotes against the original wording",
  "Assembling checklist, prioritized questions, and draft brief",
];

export default function LoadingState() {
  const [activeStep, setActiveStep] = useState(0);

  useEffect(() => {
    const timers = [
      setTimeout(() => setActiveStep(1), 900),
      setTimeout(() => setActiveStep(2), 3400),
      setTimeout(() => setActiveStep(3), 5600),
    ];
    return () => timers.forEach(clearTimeout);
  }, []);

  return (
    <section
      aria-live="polite"
      className="surface-card p-6 sm:p-8 animate-fade-up"
    >
      <div className="flex items-center gap-3 mb-5">
        <div className="w-9 h-9 rounded-xl bg-brand-50 border border-brand-100 flex items-center justify-center">
          <Loader2 className="w-5 h-5 text-brand-700 animate-spin" />
        </div>
        <div>
          <h2 className="text-base font-bold text-slate-900">
            Analyzing your client brief…
          </h2>
          <p className="text-xs text-slate-500">
            Extracting only evidence-backed requirements and checking for gaps.
          </p>
        </div>
      </div>

      <ol className="space-y-2.5">
        {STEPS.map((label, idx) => {
          const isDone = idx < activeStep;
          const isCurrent = idx === activeStep;
          return (
            <li
              key={label}
              className={`flex items-center gap-2.5 text-sm transition-colors ${
                isDone
                  ? "text-emerald-800"
                  : isCurrent
                    ? "text-slate-900 font-medium"
                    : "text-slate-400"
              }`}
            >
              {isDone ? (
                <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
              ) : isCurrent ? (
                <Loader2 className="w-4 h-4 text-brand-600 animate-spin shrink-0" />
              ) : (
                <span className="w-4 h-4 rounded-full border border-slate-200 shrink-0" />
              )}
              <span>{label}</span>
            </li>
          );
        })}
      </ol>
    </section>
  );
}
