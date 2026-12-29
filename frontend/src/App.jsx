import React, { useEffect, useRef, useState } from "react";
import { Check, Shield, Sparkles } from "lucide-react";
import Header from "./components/Header";
import BriefInput from "./components/BriefInput";
import ErrorBanner from "./components/ErrorBanner";
import LoadingState from "./components/LoadingState";
import AnalysisSummaryBar from "./components/AnalysisSummaryBar";
import OriginalRequestCard from "./components/OriginalRequestCard";
import ConfirmedRequirementsCard from "./components/ConfirmedRequirementsCard";
import UnclearRequirementsCard from "./components/UnclearRequirementsCard";
import MissingDecisionsCard from "./components/MissingDecisionsCard";
import DeliverablesChecklistCard from "./components/DeliverablesChecklistCard";
import ClarificationQuestionsCard from "./components/ClarificationQuestionsCard";
import ProjectBriefCard from "./components/ProjectBriefCard";
import { analyzeClientBrief, checkBackendHealth } from "./services/api";
import { buildBriefFromSections } from "./utils/formatters";

export default function App() {
  const [clientText, setClientText] = useState("");
  const [analysis, setAnalysis] = useState(null);
  const [checkedDeliverables, setCheckedDeliverables] = useState({});
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const [backendStatus, setBackendStatus] = useState("checking");
  const [briefLimits, setBriefLimits] = useState({ min: 15, max: 15000 });
  const [toast, setToast] = useState("");

  const resultsRef = useRef(null);
  const toastTimer = useRef(null);

  useEffect(() => {
    let active = true;
    checkBackendHealth()
      .then((info) => {
        if (!active) return;
        setBackendStatus(info.gemini_configured ? "ready" : "missing_key");
        if (
          Number.isInteger(info.min_brief_length) &&
          Number.isInteger(info.max_brief_length)
        ) {
          setBriefLimits({
            min: info.min_brief_length,
            max: info.max_brief_length,
          });
        }
      })
      .catch(() => {
        if (!active) return;
        setBackendStatus("offline");
      });
    return () => {
      active = false;
    };
  }, []);

  const showToast = (msg) => {
    setToast(msg);
    if (toastTimer.current) clearTimeout(toastTimer.current);
    toastTimer.current = setTimeout(() => setToast(""), 2400);
  };

  const handleAnalyze = async () => {
    const trimmed = clientText.trim();
    if (!trimmed) {
      setError({
        message: "Please paste a client project request before clicking Analyze My Brief.",
        code: "EMPTY_INPUT",
      });
      return;
    }

    setError(null);
    setIsLoading(true);
    try {
      const result = await analyzeClientBrief(clientText);
      setAnalysis(result);
      setCheckedDeliverables({});
      setBackendStatus("ready");
      setTimeout(() => {
        resultsRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
      }, 120);
    } catch (err) {
      setError({
        message: err.message || "Could not analyze the brief. Please try again.",
        code: err.code || "ERROR",
      });
      if (err.code === "MISSING_API_KEY") setBackendStatus("missing_key");
      if (err.code === "NETWORK_ERROR" || err.code === "BACKEND_UNREACHABLE") {
        setBackendStatus("offline");
      }
    } finally {
      setIsLoading(false);
    }
  };

  const handleClear = () => {
    setClientText("");
    setAnalysis(null);
    setError(null);
    setCheckedDeliverables({});
  };

  // --- Immutable edit handlers for user review & editing ---

  const updateObjective = (id, value) => {
    setAnalysis((prev) => ({
      ...prev,
      confirmed_objectives: prev.confirmed_objectives.map((o) =>
        o.id === id ? { ...o, objective: value } : o
      ),
    }));
  };

  const updateRequirement = (id, field, value) => {
    setAnalysis((prev) => ({
      ...prev,
      confirmed_requirements: prev.confirmed_requirements.map((r) =>
        r.id === id ? { ...r, [field]: value } : r
      ),
    }));
  };

  const updateUnclear = (id, field, value) => {
    setAnalysis((prev) => ({
      ...prev,
      unclear_requirements: prev.unclear_requirements.map((u) =>
        u.id === id ? { ...u, [field]: value } : u
      ),
    }));
  };

  const updateMissing = (id, field, value) => {
    setAnalysis((prev) => ({
      ...prev,
      missing_decisions: prev.missing_decisions.map((m) =>
        m.id === id ? { ...m, [field]: value } : m
      ),
    }));
  };

  const updateDeliverable = (id, field, value) => {
    setAnalysis((prev) => ({
      ...prev,
      deliverables_checklist: prev.deliverables_checklist.map((d) =>
        d.id === id ? { ...d, [field]: value } : d
      ),
    }));
  };

  const addDeliverable = (itemText, status) => {
    const newId = `del-custom-${Date.now()}`;
    setAnalysis((prev) => ({
      ...prev,
      deliverables_checklist: [
        ...prev.deliverables_checklist,
        {
          id: newId,
          item: itemText,
          status,
          linked_evidence_or_reason:
            status === "Confirmed"
              ? "Added manually by freelancer during review."
              : "Added manually — pending client confirmation.",
          reclassified_by_validator: false,
          verification_note: null,
        },
      ],
    }));
    showToast("Deliverable added");
  };

  const deleteDeliverable = (id) => {
    setAnalysis((prev) => ({
      ...prev,
      deliverables_checklist: prev.deliverables_checklist.filter((d) => d.id !== id),
    }));
  };

  const toggleDeliverableChecked = (id) => {
    setCheckedDeliverables((prev) => ({ ...prev, [id]: !prev[id] }));
  };

  const updateQuestion = (id, field, value) => {
    setAnalysis((prev) => ({
      ...prev,
      clarification_questions: prev.clarification_questions.map((q) =>
        q.id === id ? { ...q, [field]: value } : q
      ),
    }));
  };

  const updateBriefOverview = (value) => {
    setAnalysis((prev) => ({
      ...prev,
      draft_project_brief: { ...prev.draft_project_brief, project_overview: value },
    }));
  };

  const updateBriefListSection = (key, lines) => {
    setAnalysis((prev) => ({
      ...prev,
      draft_project_brief: { ...prev.draft_project_brief, [key]: lines },
    }));
  };

  return (
    <div id="top" className="min-h-screen flex flex-col bg-canvas text-ink">
      <Header backendStatus={backendStatus} hasResults={Boolean(analysis)} />

      <main className="flex-1 max-w-5xl w-full mx-auto px-4 sm:px-6 pt-8 sm:pt-12 pb-20 space-y-6">
        {/* Hero */}
        <section className="max-w-2xl">
          <h1 className="text-3xl sm:text-4xl font-extrabold tracking-tight text-slate-900 leading-[1.15]">
            Turn Vague Requests into Clear Project Briefs.
          </h1>
          <p className="mt-3 text-[15.5px] sm:text-base text-slate-600 leading-relaxed">
            BriefReady analyzes informal client messages and separates{" "}
            <strong className="font-semibold text-emerald-800">exact confirmed facts</strong>,{" "}
            <strong className="font-semibold text-amber-800">ambiguous wording</strong>, and{" "}
            <strong className="font-semibold text-rose-800">missing decisions</strong>
            — then verifies every supporting quote programmatically so nothing is assumed or invented.
          </p>
        </section>

        {/* Main Input Card */}
        <BriefInput
          value={clientText}
          onChange={(val) => {
            setClientText(val);
            if (error) setError(null);
          }}
          onAnalyze={handleAnalyze}
          onClear={handleClear}
          isLoading={isLoading}
          minChars={briefLimits.min}
          maxChars={briefLimits.max}
        />

        {/* Quick 3-point differentiator strip before results */}
        {!analysis && !isLoading && (
          <section className="grid sm:grid-cols-3 gap-4 pt-2">
            <div className="rounded-xl border border-slate-200/80 bg-white/75 p-4">
              <div className="flex items-center gap-2 text-xs font-bold text-slate-900 uppercase tracking-wide mb-1.5">
                <Shield className="w-4 h-4 text-emerald-700" />
                Evidence-First Check
              </div>
              <p className="text-xs text-slate-600 leading-relaxed">
                Every confirmed item must carry an exact quote from the client message. Unverified AI claims are automatically downgraded.
              </p>
            </div>
            <div className="rounded-xl border border-slate-200/80 bg-white/75 p-4">
              <div className="flex items-center gap-2 text-xs font-bold text-slate-900 uppercase tracking-wide mb-1.5">
                <Sparkles className="w-4 h-4 text-brand-700" />
                All 10 Freelance Fields
              </div>
              <p className="text-xs text-slate-600 leading-relaxed">
                Built for websites, mobile apps, e-commerce, UI/UX, graphic design, video editing, marketing, content, SEO, and automation.
              </p>
            </div>
            <div className="rounded-xl border border-slate-200/80 bg-white/75 p-4">
              <div className="flex items-center gap-2 text-xs font-bold text-slate-900 uppercase tracking-wide mb-1.5">
                <Check className="w-4 h-4 text-slate-700" />
                Edit &amp; Copy Ready
              </div>
              <p className="text-xs text-slate-600 leading-relaxed">
                Review, refine inline, check off deliverables, and copy individual sections or the complete brief in one click.
              </p>
            </div>
          </section>
        )}

        {/* Friendly error banner */}
        {error && (
          <ErrorBanner
            message={error.message}
            code={error.code}
            onDismiss={() => setError(null)}
            onRetry={clientText.trim().length >= briefLimits.min ? handleAnalyze : null}
          />
        )}

        {/* Loading Progress */}
        {isLoading && <LoadingState />}

        {/* Structured Evidence-First Results */}
        {analysis && !isLoading && (
          <div ref={resultsRef} className="space-y-6 pt-2 scroll-mt-20">
            <AnalysisSummaryBar analysis={analysis} />

            <OriginalRequestCard
              originalRequest={analysis.original_request}
              onCopied={showToast}
            />

            <ConfirmedRequirementsCard
              objectives={analysis.confirmed_objectives}
              requirements={analysis.confirmed_requirements}
              responsibilities={analysis.client_responsibilities}
              onUpdateObjective={updateObjective}
              onUpdateRequirement={updateRequirement}
              onCopied={showToast}
            />

            <UnclearRequirementsCard
              items={analysis.unclear_requirements}
              onUpdateItem={updateUnclear}
              onCopied={showToast}
            />

            <MissingDecisionsCard
              items={analysis.missing_decisions}
              onUpdateItem={updateMissing}
              onCopied={showToast}
            />

            <DeliverablesChecklistCard
              items={analysis.deliverables_checklist}
              checkedMap={checkedDeliverables}
              onToggleChecked={toggleDeliverableChecked}
              onUpdateItem={updateDeliverable}
              onAddItem={addDeliverable}
              onDeleteItem={deleteDeliverable}
              onCopied={showToast}
            />

            <ClarificationQuestionsCard
              questions={analysis.clarification_questions}
              onUpdateQuestion={updateQuestion}
              onCopied={showToast}
            />

            <ProjectBriefCard
              analysis={analysis}
              onUpdateOverview={updateBriefOverview}
              onUpdateListSection={updateBriefListSection}
              onSyncFromCards={() => {
                setAnalysis((prev) => ({
                  ...prev,
                  draft_project_brief: buildBriefFromSections(prev),
                }));
                showToast("Brief synced from edited cards");
              }}
              onCopied={showToast}
            />
          </div>
        )}
      </main>

      <footer className="border-t border-slate-200/80 bg-white">
        <div className="max-w-5xl mx-auto px-4 sm:px-6 py-5 flex flex-wrap items-center justify-between gap-3 text-xs text-slate-500">
          <p>
            <strong className="text-slate-700">BriefReady</strong> — HackTheFuture Round 2 MVP by Chakka Likhitha. Stateless processing; client requests are not stored in a database.
          </p>
          <p>AI-generated drafts require human review before sharing with clients.</p>
        </div>
      </footer>

      {/* Subtle Copy Confirmation Toast */}
      {toast && (
        <div
          role="status"
          aria-live="polite"
          className="fixed bottom-5 right-5 z-50 inline-flex items-center gap-2 rounded-xl bg-slate-900 text-white text-xs font-semibold px-4 py-2.5 shadow-lg animate-fade-up"
        >
          <Check className="w-3.5 h-3.5 text-emerald-400" />
          {toast}
        </div>
      )}
    </div>
  );
}
