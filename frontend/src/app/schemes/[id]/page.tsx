"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import {
  AlertTriangle,
  ArrowLeft,
  CheckCircle2,
  ExternalLink,
  FileCheck,
  FileText,
  HelpCircle,
  MessageSquare,
  XCircle,
} from "lucide-react";
import { apiFetch } from "@/lib/api";
import { I18N } from "@/lib/i18n";
import { usePreferences } from "@/lib/theme-context";
import { EligibilityEvaluationResult, SchemeRecord } from "@/lib/types";

export default function SchemeDetailPage() {
  const params = useParams<{ id: string }>();
  const schemeId = params?.id;
  const { language } = usePreferences();
  const t = I18N[language];

  const [scheme, setScheme] = useState<SchemeRecord | null>(null);
  const [answers, setAnswers] = useState<Record<string, unknown>>({});
  const [evaluation, setEvaluation] = useState<EligibilityEvaluationResult | null>(null);
  const [loading, setLoading] = useState(true);
  const [evaluating, setEvaluating] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!schemeId) return;
    let cancelled = false;
    (async () => {
      try {
        const data = await apiFetch<SchemeRecord>(`/schemes/${schemeId}`);
        if (!cancelled) {
          setScheme(data);
        }
      } catch (err) {
        if (!cancelled) {
          setError(err instanceof Error ? err.message : "Failed to load scheme details.");
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [schemeId]);

  const handleEvaluate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!scheme) return;
    setEvaluating(true);
    setError("");
    try {
      const res = await apiFetch<EligibilityEvaluationResult>(
        `/schemes/${scheme.id}/check-eligibility`,
        {
          method: "POST",
          body: JSON.stringify({ answers, language }),
        }
      );
      setEvaluation(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Eligibility evaluation failed.");
    } finally {
      setEvaluating(false);
    }
  };

  if (loading) {
    return <div className="p-8 text-sm text-slate-500">Loading scheme details...</div>;
  }

  if (error || !scheme) {
    return (
      <div className="max-w-3xl mx-auto p-6">
        <div className="rounded-xl border border-rose-200 dark:border-rose-900 bg-rose-50 dark:bg-rose-950/40 p-4 text-sm text-rose-700 dark:text-rose-300">
          {error || "Scheme not found."}
        </div>
      </div>
    );
  }

  const askHref = `/chat?document_id=${encodeURIComponent(scheme.document_id)}&question=${encodeURIComponent(
    `Tell me about ${scheme.name} eligibility and required documents.`
  )}`;

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 py-6 space-y-6 animate-fade-slide-up">
      <Link
        href="/schemes"
        className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-600 dark:text-slate-300 hover:text-blue-700"
      >
        <ArrowLeft className="h-3.5 w-3.5" />
        <span>Back to Schemes</span>
      </Link>

      {/* Header Card */}
      <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-xs space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <span className="px-3 py-1 rounded-full bg-amber-50 dark:bg-amber-950/60 text-amber-800 dark:text-amber-300 text-xs font-semibold uppercase">
            {scheme.jurisdiction} • {scheme.category}
          </span>
          <div className="flex flex-wrap items-center gap-2">
            <Link
              href={`/viewer/${scheme.document_id}?page=${scheme.source_pages?.[0] || 1}`}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl border border-slate-300 dark:border-slate-700 text-xs font-semibold hover:bg-slate-100 dark:hover:bg-slate-800"
            >
              <FileText className="h-3.5 w-3.5" />
              <span>View Official PDF</span>
            </Link>
            <Link
              href={askHref}
              className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-xl bg-blue-700 hover:bg-blue-800 text-white text-xs font-semibold"
            >
              <MessageSquare className="h-3.5 w-3.5" />
              <span>{t.schemes.askAboutScheme}</span>
            </Link>
          </div>
        </div>

        <h1 className="text-2xl font-bold text-slate-900 dark:text-white">{scheme.name}</h1>
        <p className="text-sm text-slate-600 dark:text-slate-300 leading-relaxed">{scheme.summary}</p>

        {scheme.benefits && (
          <div className="rounded-xl border border-emerald-200 dark:border-emerald-900 bg-emerald-50/60 dark:bg-emerald-950/30 p-4 text-sm text-emerald-900 dark:text-emerald-200">
            <span className="font-bold">Documented Benefits: </span>
            {scheme.benefits}
          </div>
        )}

        {scheme.official_url && (
          <a
            href={scheme.official_url}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1.5 text-xs font-semibold text-blue-700 dark:text-blue-400 hover:underline"
          >
            <span>{t.schemes.officialLink}: {scheme.official_url}</span>
            <ExternalLink className="h-3.5 w-3.5" />
          </a>
        )}
      </div>

      {/* Required Documents & Steps */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 space-y-3">
          <h2 className="text-base font-bold text-slate-900 dark:text-white flex items-center gap-2">
            <FileCheck className="h-4 w-4 text-blue-600" />
            <span>{t.schemes.requiredDocs}</span>
          </h2>
          {scheme.required_documents.length === 0 ? (
            <p className="text-xs text-slate-500">Refer to source PDF for full document list.</p>
          ) : (
            <ul className="space-y-2 text-xs sm:text-sm text-slate-700 dark:text-slate-300">
              {scheme.required_documents.map((doc, idx) => (
                <li key={idx} className="flex items-start gap-2">
                  <CheckCircle2 className="h-4 w-4 text-emerald-600 shrink-0 mt-0.5" />
                  <span>{doc}</span>
                </li>
              ))}
            </ul>
          )}
        </div>

        <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 space-y-3">
          <h2 className="text-base font-bold text-slate-900 dark:text-white">
            {t.schemes.applicationSteps}
          </h2>
          {scheme.application_steps.length === 0 ? (
            <p className="text-xs text-slate-500">Refer to official portal or source PDF.</p>
          ) : (
            <ol className="space-y-2.5 text-xs sm:text-sm text-slate-700 dark:text-slate-300 list-decimal list-inside">
              {scheme.application_steps.map((step, idx) => (
                <li key={idx} className="leading-relaxed">
                  {step}
                </li>
              ))}
            </ol>
          )}
        </div>
      </div>

      {/* Preliminary Eligibility Checker */}
      <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 space-y-4">
        <div className="flex items-start justify-between gap-4">
          <div>
            <h2 className="text-lg font-bold text-slate-900 dark:text-white">
              {t.schemes.eligibilityCheck}
            </h2>
            <p className="text-xs text-amber-700 dark:text-amber-300 mt-1 flex items-center gap-1.5">
              <AlertTriangle className="h-3.5 w-3.5 shrink-0" />
              <span>{t.schemes.disclaimer}</span>
            </p>
          </div>
        </div>

        {scheme.eligibility_criteria.length === 0 ? (
          <p className="text-xs text-slate-500">
            No structured criteria rules extracted yet. Ask the AI Assistant directly using the button above.
          </p>
        ) : (
          <form onSubmit={handleEvaluate} className="space-y-4">
            <div className="space-y-3">
              {scheme.eligibility_criteria.map((criterion) => {
                const key = criterion.key;
                const questionText =
                  (language === "hi" && criterion.question_hi) ||
                  (language === "te" && criterion.question_te) ||
                  criterion.question;

                return (
                  <div
                    key={key}
                    className="rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50/60 dark:bg-slate-800/40 p-3.5 flex flex-col sm:flex-row sm:items-center justify-between gap-3"
                  >
                    <div className="text-xs sm:text-sm text-slate-800 dark:text-slate-200">
                      <p className="font-medium">{questionText}</p>
                      {criterion.source_page && (
                        <span className="text-[11px] text-slate-500">
                          Ref: Page {criterion.source_page}
                        </span>
                      )}
                    </div>

                    {criterion.field_type === "boolean" ? (
                      <div className="flex items-center gap-2 shrink-0">
                        {[
                          { label: "Yes", value: true },
                          { label: "No", value: false },
                        ].map((opt) => (
                          <button
                            key={opt.label}
                            type="button"
                            onClick={() => setAnswers((prev) => ({ ...prev, [key]: opt.value }))}
                            className={`px-3.5 py-1.5 rounded-lg text-xs font-semibold border transition-colors ${
                              answers[key] === opt.value
                                ? "bg-blue-700 border-blue-700 text-white"
                                : "bg-white dark:bg-slate-900 border-slate-300 dark:border-slate-700 text-slate-700 dark:text-slate-300"
                            }`}
                          >
                            {opt.label}
                          </button>
                        ))}
                      </div>
                    ) : (
                      <input
                        type={criterion.field_type === "number" ? "number" : "text"}
                        value={String(answers[key] ?? "")}
                        onChange={(e) => setAnswers((prev) => ({ ...prev, [key]: e.target.value }))}
                        className="w-full sm:w-44 px-3 py-1.5 rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-xs"
                      />
                    )}
                  </div>
                );
              })}
            </div>

            <button
              type="submit"
              disabled={evaluating}
              className="px-5 py-2.5 rounded-xl bg-blue-700 hover:bg-blue-800 disabled:opacity-60 text-white text-xs font-semibold"
            >
              {evaluating ? "Evaluating..." : t.schemes.checkNow}
            </button>
          </form>
        )}

        {evaluation && (
          <div className="mt-4 rounded-xl border border-slate-200 dark:border-slate-700 p-4 space-y-3 bg-slate-50 dark:bg-slate-800/40">
            <div className="flex items-center gap-2 text-sm font-bold">
              {evaluation.preliminary_match ? (
                <span className="text-emerald-700 dark:text-emerald-400 flex items-center gap-1.5">
                  <CheckCircle2 className="h-4 w-4" />
                  Preliminary Criteria Alignment Found
                </span>
              ) : (
                <span className="text-amber-700 dark:text-amber-300 flex items-center gap-1.5">
                  <HelpCircle className="h-4 w-4" />
                  Some Criteria Unmatched or Require Verification
                </span>
              )}
            </div>
            <p className="text-xs text-slate-600 dark:text-slate-300">{evaluation.notice}</p>
            <div className="space-y-1.5">
              {evaluation.matched_criteria.map((m) => (
                <div key={m.key} className="flex items-start gap-2 text-xs">
                  {m.status === "matched" ? (
                    <CheckCircle2 className="h-4 w-4 text-emerald-600 shrink-0 mt-0.5" />
                  ) : m.status === "unmatched" ? (
                    <XCircle className="h-4 w-4 text-rose-600 shrink-0 mt-0.5" />
                  ) : (
                    <HelpCircle className="h-4 w-4 text-amber-600 shrink-0 mt-0.5" />
                  )}
                  <div>
                    <span className="font-semibold text-slate-800 dark:text-slate-200">
                      {m.label}
                    </span>
                    <span className="text-slate-500 dark:text-slate-400 ml-1.5">— {m.note}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
