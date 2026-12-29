import React, { useState } from "react";
import { CheckSquare, Plus, Trash2, AlertCircle } from "lucide-react";
import CopyButton from "./CopyButton";
import { formatDeliverablesChecklist } from "../utils/formatters";

export default function DeliverablesChecklistCard({
  items,
  checkedMap,
  onToggleChecked,
  onUpdateItem,
  onAddItem,
  onDeleteItem,
  onCopied,
}) {
  const [newTask, setNewTask] = useState("");
  const [newStatus, setNewStatus] = useState("Requires Clarification");

  const confirmed = items.filter((d) => d.status === "Confirmed");
  const pending = items.filter((d) => d.status !== "Confirmed");

  const handleAdd = (e) => {
    e.preventDefault();
    if (!newTask.trim()) return;
    onAddItem(newTask.trim(), newStatus);
    setNewTask("");
  };

  const renderGroup = (title, group, tone) => {
    const isConfirmed = tone === "confirmed";
    return (
      <div>
        <div className="flex items-center justify-between mb-2.5">
          <h3
            className={`text-xs font-bold uppercase tracking-wider flex items-center gap-1.5 ${
              isConfirmed ? "text-emerald-800" : "text-amber-800"
            }`}
          >
            {isConfirmed ? (
              <CheckSquare className="w-3.5 h-3.5" />
            ) : (
              <AlertCircle className="w-3.5 h-3.5" />
            )}
            {title} ({group.length})
          </h3>
        </div>

        {group.length === 0 ? (
          <p className="text-xs text-slate-500 bg-slate-50 border border-dashed border-slate-200 rounded-xl p-3">
            {isConfirmed
              ? "No deliverables are explicitly confirmed yet."
              : "No pending deliverables awaiting clarification."}
          </p>
        ) : (
          <ul className="space-y-2">
            {group.map((d) => {
              const checked = Boolean(checkedMap[d.id]);
              return (
                <li
                  key={d.id}
                  className={`rounded-xl border p-3 flex items-start gap-2.5 transition-colors ${
                    isConfirmed
                      ? "bg-emerald-50/30 border-emerald-200/70"
                      : "bg-amber-50/30 border-amber-200/70"
                  }`}
                >
                  <input
                    type="checkbox"
                    checked={checked}
                    onChange={() => onToggleChecked(d.id)}
                    aria-label={`Mark deliverable "${d.item}" complete`}
                    className="mt-1.5 h-4 w-4 rounded border-slate-300 text-brand-700 focus:ring-brand-600 cursor-pointer"
                  />
                  <div className="flex-1 min-w-0">
                    <input
                      type="text"
                      value={d.item}
                      onChange={(e) =>
                        onUpdateItem(d.id, "item", e.target.value)
                      }
                      aria-label="Edit deliverable item"
                      className={`editable-input text-sm font-medium ${
                        checked ? "line-through text-slate-400" : "text-slate-900"
                      }`}
                    />
                    {d.linked_evidence_or_reason && (
                      <p className="text-xs text-slate-600 px-2 mt-0.5 leading-relaxed">
                        {isConfirmed ? (
                          <span className="font-mono">
                            Evidence: &ldquo;{d.linked_evidence_or_reason}&rdquo;
                          </span>
                        ) : (
                          <span>{d.linked_evidence_or_reason}</span>
                        )}
                      </p>
                    )}
                    {d.verification_note && (
                      <p className="text-[11px] text-orange-800 bg-orange-100/70 border border-orange-200 rounded px-2 py-1 mx-2 mt-1.5">
                        {d.verification_note}
                      </p>
                    )}
                  </div>
                  <button
                    type="button"
                    onClick={() => onDeleteItem(d.id)}
                    aria-label={`Remove deliverable "${d.item}"`}
                    className="text-slate-400 hover:text-rose-600 p-1 rounded-md hover:bg-white transition-colors"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                </li>
              );
            })}
          </ul>
        )}
      </div>
    );
  };

  return (
    <section id="checklist" className="surface-card p-5 sm:p-6 scroll-mt-20">
      <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-lg bg-brand-50 border border-brand-100 flex items-center justify-center">
            <CheckSquare className="w-4 h-4 text-brand-700" />
          </div>
          <div>
            <h2 className="text-base font-bold text-slate-900">
              Deliverables Checklist
            </h2>
            <p className="text-xs text-slate-500">
              Speculative items are separated from confirmed commitments — edit, check off, or copy
            </p>
          </div>
        </div>
        <CopyButton
          id="copy-checklist-btn"
          label="Copy Checklist"
          variant="primary"
          getText={() => formatDeliverablesChecklist(items, checkedMap)}
          onCopied={onCopied}
        />
      </div>

      <div className="space-y-5">
        {renderGroup("Confirmed Deliverables", confirmed, "confirmed")}
        {renderGroup(
          "Deliverables Requiring Clarification",
          pending,
          "pending"
        )}
      </div>

      <form
        onSubmit={handleAdd}
        className="mt-5 pt-4 border-t border-slate-100 flex flex-col sm:flex-row gap-2"
      >
        <input
          type="text"
          value={newTask}
          onChange={(e) => setNewTask(e.target.value)}
          placeholder="Add a custom deliverable item…"
          className="flex-1 rounded-lg border border-slate-200 bg-slate-50 px-3 py-2 text-sm text-slate-900 placeholder:text-slate-400 focus:bg-white focus:border-brand-600 focus:outline-none focus:ring-2 focus:ring-brand-100"
        />
        <select
          value={newStatus}
          onChange={(e) => setNewStatus(e.target.value)}
          aria-label="Deliverable confirmation status"
          className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs font-medium text-slate-700"
        >
          <option value="Requires Clarification">Requires Clarification</option>
          <option value="Confirmed">Confirmed</option>
        </select>
        <button
          type="submit"
          disabled={!newTask.trim()}
          className="inline-flex items-center justify-center gap-1.5 text-xs font-semibold text-white bg-slate-900 hover:bg-slate-800 disabled:bg-slate-300 rounded-lg px-3.5 py-2 transition-colors"
        >
          <Plus className="w-3.5 h-3.5" />
          Add Item
        </button>
      </form>
    </section>
  );
}
