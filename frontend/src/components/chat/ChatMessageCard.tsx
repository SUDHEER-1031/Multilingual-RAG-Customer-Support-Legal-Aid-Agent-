"use client";

import React, { useState } from "react";
import Link from "next/link";
import {
  AlertTriangle,
  BookCheck,
  ExternalLink,
  FileText,
  Info,
  Scale,
  ShieldAlert,
  Sparkles,
  Volume2,
} from "lucide-react";
import { API_BASE_URL, getStoredToken } from "@/lib/api";
import { I18N } from "@/lib/i18n";
import { ChatMessage, SupportedLanguage } from "@/lib/types";

interface ChatMessageCardProps {
  message: ChatMessage;
  uiLanguage: SupportedLanguage;
  ttsEnabled?: boolean;
}

export function ChatMessageCard({
  message,
  uiLanguage,
  ttsEnabled = false,
}: ChatMessageCardProps) {
  const t = I18N[uiLanguage];
  const [speaking, setSpeaking] = useState(false);

  const playSpeech = async () => {
    if (speaking) {
      window.speechSynthesis?.cancel();
      setSpeaking(false);
      return;
    }
    setSpeaking(true);
    try {
      const token = getStoredToken();
      const resp = await fetch(`${API_BASE_URL}/voice/synthesize`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
        },
        body: JSON.stringify({
          text: message.content.slice(0, 1400),
          language: message.detected_language || uiLanguage,
        }),
      });
      if (resp.ok) {
        const blob = await resp.blob();
        const url = URL.createObjectURL(blob);
        const audio = new Audio(url);
        audio.onended = () => {
          setSpeaking(false);
          URL.revokeObjectURL(url);
        };
        await audio.play();
        return;
      }
    } catch {
      // Fall back to Web Speech API
    }

    if (typeof window !== "undefined" && "speechSynthesis" in window) {
      const utter = new SpeechSynthesisUtterance(message.content);
      utter.lang =
        message.detected_language === "te"
          ? "te-IN"
          : message.detected_language === "hi"
            ? "hi-IN"
            : "en-IN";
      utter.onend = () => setSpeaking(false);
      utter.onerror = () => setSpeaking(false);
      window.speechSynthesis.speak(utter);
    } else {
      setSpeaking(false);
    }
  };

  if (message.role === "user") {
    return (
      <div className="flex justify-end animate-fade-slide-up">
        <div className="max-w-2xl rounded-2xl rounded-br-xs bg-blue-700 text-white px-4 py-3 shadow-xs">
          <p className="text-sm whitespace-pre-wrap leading-relaxed">{message.content}</p>
          <div className="mt-1.5 text-[10px] text-blue-200 uppercase tracking-wider text-right">
            {message.detected_language}
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="flex justify-start animate-fade-slide-up">
      <div className="w-full max-w-3xl rounded-2xl rounded-bl-xs border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 sm:p-5 shadow-xs space-y-4">
        {/* Status header */}
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex flex-wrap items-center gap-2">
            {message.is_grounded ? (
              <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-emerald-50 dark:bg-emerald-950/60 text-emerald-700 dark:text-emerald-300 text-xs font-semibold">
                <BookCheck className="h-3.5 w-3.5" />
                <span>Document Grounded</span>
              </span>
            ) : (
              <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-amber-50 dark:bg-amber-950/60 text-amber-700 dark:text-amber-300 text-xs font-semibold">
                <ShieldAlert className="h-3.5 w-3.5" />
                <span>Unverified / Missing in Docs</span>
              </span>
            )}
            <span className="px-2 py-0.5 rounded-md bg-slate-100 dark:bg-slate-800 text-[11px] font-semibold uppercase text-slate-600 dark:text-slate-300">
              {message.detected_language}
            </span>
          </div>

          {ttsEnabled && (
            <button
              type="button"
              onClick={playSpeech}
              className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-xs font-medium border transition-colors ${
                speaking
                  ? "border-blue-600 bg-blue-50 dark:bg-blue-950 text-blue-700 dark:text-blue-300"
                  : "border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800"
              }`}
            >
              <Volume2 className="h-3.5 w-3.5" />
              <span>{speaking ? "Stop Audio" : "Listen"}</span>
            </button>
          )}
        </div>

        {/* Outdated Document Warning */}
        {message.is_outdated_warning && (
          <div className="flex items-start gap-2.5 rounded-xl border border-amber-200 dark:border-amber-800/70 bg-amber-50/80 dark:bg-amber-950/40 p-3 text-xs text-amber-900 dark:text-amber-200">
            <AlertTriangle className="h-4 w-4 shrink-0 mt-0.5 text-amber-600 dark:text-amber-400" />
            <span>{t.chat.outdatedWarning}</span>
          </div>
        )}

        {/* Primary Grounded Answer */}
        <div className="text-sm text-slate-800 dark:text-slate-100 whitespace-pre-wrap leading-relaxed">
          {message.content}
        </div>

        {/* Explicit Separation: Official Document Facts vs AI Explanation */}
        {(message.official_facts || message.ai_explanation) && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3 pt-1">
            {message.official_facts && (
              <div className="rounded-xl border border-emerald-200 dark:border-emerald-900/70 bg-emerald-50/50 dark:bg-emerald-950/30 p-3.5">
                <div className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wide text-emerald-800 dark:text-emerald-300 mb-1.5">
                  <FileText className="h-3.5 w-3.5" />
                  <span>{t.chat.officialFacts}</span>
                </div>
                <p className="text-xs text-slate-700 dark:text-slate-300 whitespace-pre-wrap leading-relaxed">
                  {message.official_facts}
                </p>
              </div>
            )}
            {message.ai_explanation && (
              <div className="rounded-xl border border-blue-200 dark:border-blue-900/70 bg-blue-50/50 dark:bg-blue-950/30 p-3.5">
                <div className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wide text-blue-800 dark:text-blue-300 mb-1.5">
                  <Sparkles className="h-3.5 w-3.5" />
                  <span>{t.chat.aiExplanation}</span>
                </div>
                <p className="text-xs text-slate-700 dark:text-slate-300 whitespace-pre-wrap leading-relaxed">
                  {message.ai_explanation}
                </p>
              </div>
            )}
          </div>
        )}

        {/* Source Citations */}
        {message.citations && message.citations.length > 0 && (
          <div className="pt-2 border-t border-slate-100 dark:border-slate-800 space-y-2">
            <div className="text-xs font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider">
              {t.chat.sources}
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
              {message.citations.map((cit, idx) => (
                <div
                  key={`${cit.document_id}-${cit.page_number}-${idx}`}
                  className="rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50/80 dark:bg-slate-800/40 p-2.5 text-xs space-y-1"
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-semibold text-slate-800 dark:text-slate-200 truncate">
                      {cit.document_name}
                    </span>
                    <span className="shrink-0 px-1.5 py-0.5 rounded bg-blue-100 dark:bg-blue-950 text-blue-800 dark:text-blue-300 font-semibold">
                      p. {cit.page_number}
                    </span>
                  </div>
                  <p className="text-[11px] text-slate-600 dark:text-slate-400 line-clamp-2">
                    &ldquo;{cit.excerpt}&rdquo;
                  </p>
                  <div className="flex items-center justify-between text-[11px] pt-0.5">
                    <span className="text-slate-500">
                      {cit.jurisdiction || "Official"} {cit.publication_date ? `• ${cit.publication_date}` : ""}
                    </span>
                    {cit.document_id && (
                      <Link
                        href={`/viewer/${cit.document_id}?page=${cit.page_number}`}
                        className="inline-flex items-center gap-1 text-blue-700 dark:text-blue-400 hover:underline font-medium"
                      >
                        <span>Open PDF</span>
                        <ExternalLink className="h-3 w-3" />
                      </Link>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Legal Disclaimer */}
        {message.disclaimer && (
          <div className="flex items-start gap-2 rounded-xl border border-indigo-200 dark:border-indigo-900 bg-indigo-50/60 dark:bg-indigo-950/30 p-3 text-xs text-indigo-900 dark:text-indigo-200">
            <Scale className="h-4 w-4 shrink-0 mt-0.5 text-indigo-600 dark:text-indigo-400" />
            <span>{message.disclaimer}</span>
          </div>
        )}

        {!message.is_grounded && !message.disclaimer && (
          <div className="flex items-center gap-2 text-xs text-slate-500 dark:text-slate-400">
            <Info className="h-3.5 w-3.5" />
            <span>{t.chat.noEvidence}</span>
          </div>
        )}
      </div>
    </div>
  );
}
