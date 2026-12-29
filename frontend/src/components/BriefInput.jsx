import React, { useState } from "react";
import { ArrowRight, RotateCcw, Sparkles, ChevronDown } from "lucide-react";
import { EXAMPLE_REQUESTS } from "../data/exampleRequests";

const DEFAULT_MIN_CHARS = 15;
const DEFAULT_MAX_CHARS = 15000;

export default function BriefInput({
  value,
  onChange,
  onAnalyze,
  onClear,
  isLoading,
  minChars = DEFAULT_MIN_CHARS,
  maxChars = DEFAULT_MAX_CHARS,
}) {
  const [exampleIndex, setExampleIndex] = useState(0);
  const [showExamples, setShowExamples] = useState(false);

  const length = value.trim().length;
  const isTooLong = length > maxChars;
  const canAnalyze = !isLoading && length >= minChars && !isTooLong;

  const handleLoadNextExample = () => {
    const sample = EXAMPLE_REQUESTS[exampleIndex % EXAMPLE_REQUESTS.length];
    onChange(sample.text);
    setExampleIndex((prev) => (prev + 1) % EXAMPLE_REQUESTS.length);
  };

  const handleKeyDown = (e) => {
    if ((e.metaKey || e.ctrlKey) && e.key === "Enter" && canAnalyze) {
      onAnalyze();
    }
  };

  return (
    <section className="surface-card p-5 sm:p-7 shadow-elevated">
      <div className="flex flex-wrap items-start justify-between gap-3 mb-3">
        <div>
          <label
            htmlFor="client-request-input"
            className="block text-sm font-bold text-slate-900"
          >
            Paste Original Client Request
          </label>
          <p className="text-xs text-slate-500 mt-0.5">
            Drop an email, chat message, or project note as-is. Supports web, mobile, e-commerce, design, video, marketing, SEO, content, and automation briefs.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <button
            id="example-request-btn"
            type="button"
            onClick={handleLoadNextExample}
            disabled={isLoading}
            className="inline-flex items-center gap-1.5 text-xs font-semibold text-brand-700 bg-brand-50 border border-brand-100 hover:bg-brand-100/80 rounded-lg px-3 py-1.5 transition-colors disabled:opacity-50"
          >
            <Sparkles className="w-3.5 h-3.5" />
            Example Request
          </button>

          <button
            id="toggle-categories-btn"
            type="button"
            onClick={() => setShowExamples((s) => !s)}
            className="inline-flex items-center gap-1 text-xs font-medium text-slate-600 hover:text-slate-900 border border-slate-200 rounded-lg px-2.5 py-1.5 transition-colors"
            aria-expanded={showExamples}
          >
            10 types
            <ChevronDown
              className={`w-3.5 h-3.5 transition-transform ${showExamples ? "rotate-180" : ""}`}
            />
          </button>
        </div>
      </div>

      {showExamples && (
        <div className="flex flex-wrap gap-1.5 mb-3 pb-3 border-b border-slate-100">
          {EXAMPLE_REQUESTS.map((sample, idx) => (
            <button
              key={sample.id}
              type="button"
              disabled={isLoading}
              onClick={() => {
                onChange(sample.text);
                setExampleIndex((idx + 1) % EXAMPLE_REQUESTS.length);
              }}
              className="text-xs font-medium px-2.5 py-1 rounded-md border border-slate-200 bg-slate-50 text-slate-700 hover:border-brand-600 hover:bg-brand-50 hover:text-brand-800 transition-colors"
            >
              {sample.label}
            </button>
          ))}
        </div>
      )}

      <textarea
        id="client-request-input"
        rows={6}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        onKeyDown={handleKeyDown}
        disabled={isLoading}
        placeholder='Example: "Hi! Build a website like Amazon to sell handmade products. Make it modern, professional, and finish everything as soon as possible."'
        className={`w-full rounded-xl border bg-slate-50/50 px-4 py-3.5 text-[15px] leading-relaxed text-slate-900 placeholder:text-slate-400 resize-y transition-colors focus:bg-white focus:outline-none focus:ring-2 ${
          isTooLong
            ? "border-rose-400 focus:border-rose-500 focus:ring-rose-100"
            : "border-slate-200 focus:border-brand-600 focus:ring-brand-100"
        } disabled:opacity-60`}
      />

      <div className="mt-4 flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-3 text-xs">
          <span
            className={`font-mono ${
              isTooLong
                ? "text-rose-600 font-semibold"
                : length > 0 && length < minChars
                  ? "text-amber-700"
                  : "text-slate-500"
            }`}
          >
            {length.toLocaleString()} / {maxChars.toLocaleString()} chars
          </span>
          {length > 0 && length < minChars && (
            <span className="text-amber-700">
              Add {minChars - length} more character{minChars - length === 1 ? "" : "s"}
            </span>
          )}
          <span className="text-slate-400 hidden sm:inline">
            Ctrl / ⌘ + Enter to analyze
          </span>
        </div>

        <div className="flex items-center gap-2.5">
          {value.length > 0 && (
            <button
              id="clear-brief-btn"
              type="button"
              onClick={onClear}
              disabled={isLoading}
              className="inline-flex items-center gap-1.5 text-sm font-medium text-slate-600 hover:text-slate-900 px-3 py-2 rounded-lg hover:bg-slate-100 transition-colors disabled:opacity-50"
            >
              <RotateCcw className="w-3.5 h-3.5" />
              Clear
            </button>
          )}
          <button
            id="analyze-brief-btn"
            type="button"
            onClick={onAnalyze}
            disabled={!canAnalyze}
            className="inline-flex items-center gap-2 text-sm font-semibold text-white bg-brand-700 hover:bg-brand-800 disabled:bg-slate-300 disabled:cursor-not-allowed rounded-xl px-5 py-2.5 shadow-sm transition-all"
          >
            {isLoading ? "Analyzing…" : "Analyze My Brief"}
            {!isLoading && <ArrowRight className="w-4 h-4" />}
          </button>
        </div>
      </div>
    </section>
  );
}
