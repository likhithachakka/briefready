import React from "react";
import { FileText, Lock } from "lucide-react";
import CopyButton from "./CopyButton";

export default function OriginalRequestCard({ originalRequest, onCopied }) {
  return (
    <section id="original" className="surface-card p-5 sm:p-6 scroll-mt-20">
      <div className="flex flex-wrap items-center justify-between gap-3 mb-3">
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-lg bg-slate-100 flex items-center justify-center">
            <FileText className="w-4 h-4 text-slate-700" />
          </div>
          <div>
            <h2 className="text-base font-bold text-slate-900">
              Original Client Request
            </h2>
            <p className="text-xs text-slate-500 flex items-center gap-1">
              <Lock className="w-3 h-3" />
              Preserved verbatim — never rewritten or silently modified
            </p>
          </div>
        </div>
        <CopyButton
          label="Copy Original"
          getText={() => originalRequest}
          onCopied={onCopied}
        />
      </div>

      <blockquote className="font-mono text-[13.5px] leading-relaxed text-slate-800 bg-slate-50 border border-slate-200 rounded-xl p-4 whitespace-pre-wrap">
        {originalRequest}
      </blockquote>
    </section>
  );
}
