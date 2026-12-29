import React from "react";
import { AlertCircle, X } from "lucide-react";

export default function ErrorBanner({ message, code, onDismiss, onRetry }) {
  if (!message) return null;

  return (
    <div
      role="alert"
      className="rounded-xl border border-rose-200 bg-rose-50/90 p-4 flex items-start gap-3 animate-fade-up"
    >
      <AlertCircle className="w-5 h-5 text-rose-700 shrink-0 mt-0.5" />
      <div className="flex-1 min-w-0">
        <p className="text-sm font-semibold text-rose-900">Unable to analyze brief</p>
        <p className="text-sm text-rose-800 mt-0.5 leading-relaxed">{message}</p>
        {code && (
          <p className="text-[11px] font-mono text-rose-600 mt-1.5 uppercase tracking-wide">
            Code: {code}
          </p>
        )}
        {onRetry && (
          <button
            type="button"
            onClick={onRetry}
            className="mt-2.5 text-xs font-semibold text-rose-900 underline underline-offset-2 hover:text-rose-700"
          >
            Try again
          </button>
        )}
      </div>
      {onDismiss && (
        <button
          type="button"
          onClick={onDismiss}
          aria-label="Dismiss error"
          className="text-rose-600 hover:text-rose-900 p-1 rounded-md hover:bg-rose-100/70 transition-colors"
        >
          <X className="w-4 h-4" />
        </button>
      )}
    </div>
  );
}
