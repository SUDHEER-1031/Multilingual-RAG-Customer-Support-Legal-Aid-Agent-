"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  AlertTriangle,
  ExternalLink,
  FileText,
  Loader2,
  PhoneCall,
  Scale,
  Send,
  ShieldAlert,
} from "lucide-react";
import { ChatMessageCard } from "@/components/chat/ChatMessageCard";
import { VoiceRecorder } from "@/components/chat/VoiceRecorder";
import { apiFetch } from "@/lib/api";
import { I18N } from "@/lib/i18n";
import { usePreferences } from "@/lib/theme-context";
import { ChatMessage, SupportedLanguage } from "@/lib/types";

interface LegalOverview {
  disclaimer: string;
  jurisdictions: string[];
  documents: Array<{
    id: string;
    title: string;
    category: string;
    jurisdiction: string;
    language: string;
    publication_date?: string | null;
    official_url?: string | null;
    is_outdated: boolean;
    status: string;
  }>;
  legal_aid_channels: Array<{
    name: string;
    level: string;
    helpline?: string | null;
    portal?: string | null;
    description: string;
  }>;
}

export default function LegalPage() {
  const { language, ttsEnabled } = usePreferences();
  const t = I18N[language];

  const [overview, setOverview] = useState<LegalOverview | null>(null);
  const [jurisdiction, setJurisdiction] = useState("");
  const [question, setQuestion] = useState("");
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    (async () => {
      try {
        const params = new URLSearchParams({ language });
        if (jurisdiction) params.set("jurisdiction", jurisdiction);
        const data = await apiFetch<LegalOverview>(`/legal/overview?${params.toString()}`);
        setOverview(data);
      } catch {
        // Non-fatal if overview fails
      }
    })();
  }, [language, jurisdiction]);

  const askLegal = async (e: React.FormEvent) => {
    e.preventDefault();
    const q = question.trim();
    if (!q || loading) return;

    setError("");
    setMessages((prev) => [
      ...prev,
      {
        id: `u-${Date.now()}`,
        role: "user",
        content: q,
        detected_language: language,
        is_grounded: true,
        is_outdated_warning: false,
        citations: [],
        created_at: new Date().toISOString(),
      },
    ]);
    setQuestion("");
    setLoading(true);

    try {
      const resp = await apiFetch<{
        conversation_id: string | null;
        response_language: SupportedLanguage;
        answer: string;
        official_facts?: string | null;
        ai_explanation?: string | null;
        is_grounded: boolean;
        is_outdated_warning: boolean;
        disclaimer?: string | null;
        citations: ChatMessage["citations"];
      }>("/legal/ask", {
        method: "POST",
        body: JSON.stringify({
          question: q,
          conversation_id: conversationId,
          preferred_language: "auto",
          jurisdiction: jurisdiction || undefined,
        }),
      });
      if (resp.conversation_id) setConversationId(resp.conversation_id);
      setMessages((prev) => [
        ...prev,
        {
          id: `a-${Date.now()}`,
          role: "assistant",
          content: resp.answer,
          official_facts: resp.official_facts,
          ai_explanation: resp.ai_explanation,
          detected_language: resp.response_language,
          is_grounded: resp.is_grounded,
          is_outdated_warning: resp.is_outdated_warning,
          disclaimer: resp.disclaimer,
          citations: resp.citations || [],
          created_at: new Date().toISOString(),
        },
      ]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to query legal assistant.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 py-6 space-y-6 animate-fade-slide-up">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-white flex items-center gap-2">
            <Scale className="h-6 w-6 text-indigo-600 dark:text-indigo-400" />
            <span>{t.legal.title}</span>
          </h1>
          <p className="text-sm text-slate-600 dark:text-slate-400 mt-1">{t.legal.subtitle}</p>
        </div>

        <div className="flex items-center gap-2">
          <span className="text-xs font-medium text-slate-500">{t.legal.jurisdictionLabel}:</span>
          <select
            value={jurisdiction}
            onChange={(e) => setJurisdiction(e.target.value)}
            className="px-3 py-1.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-xs font-medium"
          >
            <option value="">All Jurisdictions</option>
            {(overview?.jurisdictions || []).map((j) => (
              <option key={j} value={j}>
                {j}
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Mandatory Legal Disclaimer */}
      <div className="flex items-start gap-3 rounded-2xl border border-indigo-200 dark:border-indigo-900 bg-indigo-50/70 dark:bg-indigo-950/30 p-4 text-xs sm:text-sm text-indigo-950 dark:text-indigo-200">
        <ShieldAlert className="h-5 w-5 shrink-0 mt-0.5 text-indigo-600 dark:text-indigo-400" />
        <p className="leading-relaxed">{overview?.disclaimer || t.legal.disclaimerBanner}</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Legal Q&A Column */}
        <div className="lg:col-span-2 flex flex-col rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-xs overflow-hidden">
          <div className="p-4 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between">
            <h2 className="text-sm font-bold text-slate-900 dark:text-white">
              Document-Grounded Legal Q&A
            </h2>
            <span className="text-[11px] text-slate-500">Telugu • Hindi • English</span>
          </div>

          <div className="flex-1 min-h-[340px] max-h-[520px] overflow-y-auto p-4 space-y-4">
            {messages.length === 0 ? (
              <div className="text-center py-12 space-y-3">
                <Scale className="h-8 w-8 text-indigo-500 mx-auto" />
                <p className="text-xs sm:text-sm text-slate-500 max-w-md mx-auto">
                  Ask about constitutional rights, NALSA free legal aid eligibility, RTI Act timelines, or consumer commission procedures from uploaded legal PDFs.
                </p>
              </div>
            ) : (
              messages.map((m) => (
                <ChatMessageCard key={m.id} message={m} uiLanguage={language} ttsEnabled={ttsEnabled} />
              ))
            )}
            {loading && (
              <div className="flex items-center gap-2 text-xs text-slate-500">
                <Loader2 className="h-4 w-4 animate-spin" />
                <span>Retrieving statutory sections and legal aid references...</span>
              </div>
            )}
          </div>

          {error && (
            <div className="mx-4 mb-2 rounded-xl border border-rose-200 dark:border-rose-900 bg-rose-50 dark:bg-rose-950/40 p-2.5 text-xs text-rose-700 dark:text-rose-300">
              {error}
            </div>
          )}

          <form onSubmit={askLegal} className="p-3 border-t border-slate-200 dark:border-slate-800 space-y-2">
            <textarea
              rows={2}
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder={t.legal.askPlaceholder}
              className="w-full resize-none rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3 py-2 text-sm focus:outline-hidden focus:ring-2 focus:ring-indigo-600"
            />
            <div className="flex items-center justify-between">
              <VoiceRecorder
                languageHint="auto"
                onTranscript={(txt) => setQuestion((prev) => (prev ? `${prev} ${txt}` : txt))}
                onError={setError}
                labels={{
                  record: t.chat.recordVoice,
                  stop: t.chat.stopVoice,
                  listening: t.chat.listening,
                  transcribing: t.chat.transcribing,
                }}
              />
              <button
                type="submit"
                disabled={loading || !question.trim()}
                className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-indigo-700 hover:bg-indigo-800 disabled:opacity-50 text-white text-xs font-semibold"
              >
                <span>{t.chat.send}</span>
                <Send className="h-3.5 w-3.5" />
              </button>
            </div>
          </form>
        </div>

        {/* Legal Aid Authorities & Reference Docs */}
        <div className="space-y-5">
          <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 space-y-3">
            <h2 className="text-sm font-bold text-slate-900 dark:text-white flex items-center gap-2">
              <PhoneCall className="h-4 w-4 text-emerald-600" />
              <span>Official Legal Aid Services</span>
            </h2>
            <div className="space-y-2.5">
              {(overview?.legal_aid_channels || []).map((ch) => (
                <div
                  key={ch.name}
                  className="rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50/70 dark:bg-slate-800/40 p-3 text-xs space-y-1"
                >
                  <div className="font-semibold text-slate-900 dark:text-white">{ch.name}</div>
                  <p className="text-slate-600 dark:text-slate-400">{ch.description}</p>
                  <div className="flex flex-wrap items-center gap-3 pt-1">
                    {ch.helpline && (
                      <span className="font-semibold text-emerald-700 dark:text-emerald-400">
                        Helpline: {ch.helpline}
                      </span>
                    )}
                    {ch.portal && (
                      <a
                        href={ch.portal}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="inline-flex items-center gap-1 text-blue-700 dark:text-blue-400 hover:underline"
                      >
                        <span>Portal</span>
                        <ExternalLink className="h-3 w-3" />
                      </a>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 space-y-3">
            <h2 className="text-sm font-bold text-slate-900 dark:text-white flex items-center gap-2">
              <FileText className="h-4 w-4 text-blue-600" />
              <span>Legal Reference Documents</span>
            </h2>
            {(overview?.documents || []).length === 0 ? (
              <p className="text-xs text-slate-500">
                No legal aid PDFs uploaded yet. Upload legal handbooks in the Admin Dashboard.
              </p>
            ) : (
              <div className="space-y-2">
                {overview?.documents.map((doc) => (
                  <Link
                    key={doc.id}
                    href={`/viewer/${doc.id}?page=1`}
                    className="block rounded-xl border border-slate-200 dark:border-slate-800 p-3 hover:border-blue-400 transition-colors text-xs space-y-1"
                  >
                    <div className="font-semibold text-slate-800 dark:text-slate-200">{doc.title}</div>
                    <div className="flex flex-wrap items-center justify-between gap-2 text-[11px] text-slate-500">
                      <span>{doc.jurisdiction}</span>
                      <span>{doc.publication_date || "Date N/A"}</span>
                    </div>
                    {doc.is_outdated && (
                      <div className="inline-flex items-center gap-1 text-[11px] text-amber-700 dark:text-amber-300">
                        <AlertTriangle className="h-3 w-3" />
                        <span>May require latest circular verification</span>
                      </div>
                    )}
                  </Link>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
