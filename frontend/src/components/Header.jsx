import React from "react";
import { ShieldCheck } from "lucide-react";

export default function Header({ backendStatus, hasResults }) {
  const statusPill = () => {
    if (backendStatus === "ready") {
      return (
        <span className="inline-flex items-center gap-1.5 text-xs font-medium text-emerald-800 bg-emerald-50 border border-emerald-200 rounded-full px-2.5 py-1">
          <span className="w-1.5 h-1.5 rounded-full bg-emerald-600" />
          AI Ready
        </span>
      );
    }
    if (backendStatus === "missing_key") {
      return (
        <span className="inline-flex items-center gap-1.5 text-xs font-medium text-amber-800 bg-amber-50 border border-amber-200 rounded-full px-2.5 py-1">
          <span className="w-1.5 h-1.5 rounded-full bg-amber-600" />
          API Key Needed
        </span>
      );
    }
    if (backendStatus === "offline") {
      return (
        <span className="inline-flex items-center gap-1.5 text-xs font-medium text-rose-800 bg-rose-50 border border-rose-200 rounded-full px-2.5 py-1">
          <span className="w-1.5 h-1.5 rounded-full bg-rose-600" />
          Backend Offline
        </span>
      );
    }
    return null;
  };

  return (
    <header className="sticky top-0 z-30 bg-white/90 backdrop-blur-md border-b border-slate-200/80">
      <div className="max-w-5xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
        <a
          href="#top"
          className="flex items-center gap-2.5 group focus-visible:rounded-lg"
          aria-label="BriefReady home"
        >
          <div className="w-8 h-8 rounded-lg bg-brand-700 flex items-center justify-center shadow-sm">
            <ShieldCheck className="w-[18px] h-[18px] text-white" strokeWidth={2.2} />
          </div>
          <div className="flex flex-col leading-tight">
            <span className="text-base font-bold tracking-tight text-slate-900">
              BriefReady
            </span>
            <span className="text-[11px] font-medium text-slate-500 hidden sm:block">
              Evidence-First AI Brief Analyzer
            </span>
          </div>
        </a>

        <nav className="flex items-center gap-4">
          {hasResults && (
            <div className="hidden md:flex items-center gap-3 text-xs font-medium text-slate-600">
              <a href="#confirmed" className="hover:text-slate-900 transition-colors">
                Confirmed
              </a>
              <a href="#unclear" className="hover:text-slate-900 transition-colors">
                Unclear
              </a>
              <a href="#missing" className="hover:text-slate-900 transition-colors">
                Missing
              </a>
              <a href="#checklist" className="hover:text-slate-900 transition-colors">
                Checklist
              </a>
              <a href="#questions" className="hover:text-slate-900 transition-colors">
                Questions
              </a>
              <a href="#brief" className="hover:text-slate-900 transition-colors">
                Final Brief
              </a>
            </div>
          )}
          {statusPill()}
        </nav>
      </div>
    </header>
  );
}
