import React, { useState } from "react";
import { Check, Copy } from "lucide-react";

/**
 * Reusable accessible copy button with clear inline success feedback
 * and safe fallback for browsers restricting navigator.clipboard.
 */
export default function CopyButton({
  getText,
  label = "Copy",
  copiedLabel = "Copied",
  variant = "secondary",
  size = "sm",
  onCopied,
  id,
}) {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    const text = typeof getText === "function" ? getText() : String(getText || "");
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(text);
      } else {
        const helper = document.createElement("textarea");
        helper.value = text;
        helper.setAttribute("readonly", "");
        helper.style.position = "fixed";
        helper.style.opacity = "0";
        document.body.appendChild(helper);
        helper.select();
        document.execCommand("copy");
        document.body.removeChild(helper);
      }
      setCopied(true);
      if (onCopied) onCopied(`${label} copied to clipboard`);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      if (onCopied) onCopied("Could not access clipboard. Please select and copy manually.");
    }
  };

  const base =
    "inline-flex items-center gap-1.5 font-medium rounded-lg transition-all duration-150 whitespace-nowrap select-none";
  const sizes = {
    sm: "text-xs px-2.5 py-1.5",
    md: "text-sm px-3.5 py-2",
  };
  const variants = {
    primary: copied
      ? "bg-emerald-700 text-white border border-emerald-700"
      : "bg-brand-700 text-white border border-brand-700 hover:bg-brand-800 shadow-sm",
    secondary: copied
      ? "bg-emerald-50 text-emerald-800 border border-emerald-200"
      : "bg-white text-slate-700 border border-slate-200 hover:border-slate-300 hover:bg-slate-50",
    ghost: copied
      ? "bg-emerald-50 text-emerald-800 border border-emerald-200"
      : "bg-slate-100/80 text-slate-700 border border-transparent hover:bg-slate-200/70",
  };

  return (
    <button
      id={id}
      type="button"
      onClick={handleCopy}
      className={`${base} ${sizes[size]} ${variants[variant]}`}
      aria-label={label}
    >
      {copied ? (
        <Check className="w-3.5 h-3.5 shrink-0" />
      ) : (
        <Copy className="w-3.5 h-3.5 shrink-0" />
      )}
      <span>{copied ? copiedLabel : label}</span>
    </button>
  );
}
