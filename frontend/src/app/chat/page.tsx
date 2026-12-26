"use client";

import React, { Suspense, useEffect, useRef, useState } from "react";
import { useSearchParams } from "next/navigation";
import Link from "next/link";
import {
  AlertCircle,
  Loader2,
  MessageSquarePlus,
  Send,
  Sparkles,
} from "lucide-react";
import { ChatMessageCard } from "@/components/chat/ChatMessageCard";
import { VoiceRecorder } from "@/components/chat/VoiceRecorder";
import { apiFetch } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { I18N } from "@/lib/i18n";
import { usePreferences } from "@/lib/theme-context";
import { ChatMessage, ConversationDetail, SupportedLanguage } from "@/lib/types";

const SAMPLE_PROMPTS: Record<SupportedLanguage, string[]> = {
  te: [
    "రైతులకు ప్రభుత్వం అందించే పథకాల గురించి చెప్పండి.",
    "ఉచిత న్యాయ సహాయం పొందడానికి అర్హతలు ఏమిటి?",
    "RTI దరఖాస్తుకు సమాధానం ఎన్ని రోజుల్లో వస్తుంది?",
  ],
  hi: [
    "किसानों के लिए पीएम-किसान योजना की पात्रता और लाभ क्या हैं?",
    "मुफ्त कानूनी सहायता पाने की प्रक्रिया क्या है?",
    "आरटीआई आवेदन का जवाब कितने दिनों में मिलना चाहिए?",
  ],
  en: [
    "What financial assistance and documents are needed for PM-KISAN?",
    "Who is eligible for free legal aid under NALSA Section 12?",
    "What is the RTI Act response timeline for life or liberty matters?",
  ],
};

function ChatWorkspaceInner() {
  const searchParams = useSearchParams();
  const initialConvId = searchParams.get("conversation");
  const initialDocId = searchParams.get("document_id");
  const initialQuestion = searchParams.get("question");

  const { user } = useAuth();
  const { language, ttsEnabled } = usePreferences();
  const t = I18N[language];

  const [responseMode, setResponseMode] = useState<"auto" | SupportedLanguage>("auto");
  const [conversationId, setConversationId] = useState<string | null>(initialConvId);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState(initialQuestion || "");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const bottomRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (!initialConvId || !user) return;
    let cancelled = false;
    (async () => {
      try {
        const detail = await apiFetch<ConversationDetail>(
          `/history/conversations/${initialConvId}`
        );
        if (!cancelled) {
          setConversationId(detail.id);
          setMessages(detail.messages);
        }
      } catch (err) {
        if (!cancelled) {
          setError(err instanceof Error ? err.message : "Failed to load conversation.");
        }
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [initialConvId, user]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const sendMessage = async (textOverride?: string) => {
    const query = (textOverride ?? input).trim();
    if (!query || loading) return;

    setError("");
    const tempUserMsg: ChatMessage = {
      id: `local-${Date.now()}`,
      role: "user",
      content: query,
      detected_language: responseMode === "auto" ? language : responseMode,
      is_grounded: true,
      is_outdated_warning: false,
      citations: [],
      created_at: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, tempUserMsg]);
    if (!textOverride) setInput("");
    setLoading(true);

    try {
      const resp = await apiFetch<{
        conversation_id: string | null;
        detected_language: SupportedLanguage;
        response_language: SupportedLanguage;
        answer: string;
        official_facts?: string | null;
        ai_explanation?: string | null;
        is_grounded: boolean;
        is_outdated_warning: boolean;
        disclaimer?: string | null;
        citations: ChatMessage["citations"];
      }>("/chat/ask", {
        method: "POST",
        body: JSON.stringify({
          question: query,
          conversation_id: conversationId,
          preferred_language: responseMode,
          module: "chat",
          document_id: initialDocId || undefined,
        }),
      });

      if (resp.conversation_id) {
        setConversationId(resp.conversation_id);
      }

      const assistantMsg: ChatMessage = {
        id: `assistant-${Date.now()}`,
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
      };
      setMessages((prev) => [...prev, assistantMsg]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to reach AI assistant.");
    } finally {
      setLoading(false);
    }
  };

  const handleNewChat = () => {
    setConversationId(null);
    setMessages([]);
    setError("");
  };

  return (
    <div className="h-[calc(100vh-3.75rem)] flex flex-col max-w-5xl mx-auto px-4 sm:px-6 py-4">
      {/* Top Toolbar */}
      <div className="flex flex-wrap items-center justify-between gap-3 pb-3 border-b border-slate-200 dark:border-slate-800">
        <div>
          <h1 className="text-lg sm:text-xl font-bold text-slate-900 dark:text-white">
            {t.chat.title}
          </h1>
          <p className="text-xs text-slate-500 dark:text-slate-400">{t.chat.subtitle}</p>
        </div>

        <div className="flex items-center gap-2">
          <select
            value={responseMode}
            onChange={(e) => setResponseMode(e.target.value as "auto" | SupportedLanguage)}
            aria-label="Response language preference"
            className="px-3 py-1.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-xs font-medium"
          >
            <option value="auto">{t.chat.autoDetect}</option>
            <option value="en">English</option>
            <option value="hi">हिन्दी (Hindi)</option>
            <option value="te">తెలుగు (Telugu)</option>
          </select>

          <button
            type="button"
            onClick={handleNewChat}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 hover:bg-slate-100 dark:hover:bg-slate-800 text-xs font-semibold"
          >
            <MessageSquarePlus className="h-3.5 w-3.5" />
            <span>{t.chat.newChat}</span>
          </button>
        </div>
      </div>

      {!user && (
        <div className="mt-3 rounded-xl border border-blue-200 dark:border-blue-900/70 bg-blue-50/70 dark:bg-blue-950/30 px-3.5 py-2 text-xs text-blue-900 dark:text-blue-200 flex items-center justify-between gap-2">
          <span>Sign in to save your multilingual conversations and citations in Chat History.</span>
          <Link href="/login" className="font-semibold underline shrink-0">
            {t.nav.login}
          </Link>
        </div>
      )}

      {/* Messages Feed */}
      <div className="flex-1 overflow-y-auto py-4 space-y-4">
        {messages.length === 0 ? (
          <div className="h-full flex flex-col items-center justify-center text-center px-4 py-8">
            <div className="inline-flex p-3.5 rounded-2xl bg-blue-50 dark:bg-blue-950/60 text-blue-700 dark:text-blue-300 mb-4">
              <Sparkles className="h-6 w-6" />
            </div>
            <h2 className="text-base sm:text-lg font-bold text-slate-900 dark:text-white">
              {t.appName}
            </h2>
            <p className="mt-1 max-w-md text-xs sm:text-sm text-slate-500 dark:text-slate-400">
              {t.chat.subtitle}
            </p>
            <div className="mt-6 grid grid-cols-1 sm:grid-cols-3 gap-2.5 w-full max-w-3xl">
              {SAMPLE_PROMPTS[language].map((prompt) => (
                <button
                  key={prompt}
                  type="button"
                  onClick={() => setInput(prompt)}
                  className="text-left p-3 rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 hover:border-blue-400 dark:hover:border-blue-600 text-xs text-slate-700 dark:text-slate-300 transition-colors shadow-2xs"
                >
                  {prompt}
                </button>
              ))}
            </div>
          </div>
        ) : (
          messages.map((msg) => (
            <ChatMessageCard
              key={msg.id}
              message={msg}
              uiLanguage={language}
              ttsEnabled={ttsEnabled}
            />
          ))
        )}

        {loading && (
          <div className="flex items-center gap-2 text-xs text-slate-500 dark:text-slate-400 px-2">
            <Loader2 className="h-4 w-4 animate-spin text-blue-600" />
            <span>Searching official documents and verifying citations...</span>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      {/* Error Alert */}
      {error && (
        <div className="mb-2 flex items-start gap-2 rounded-xl border border-rose-200 dark:border-rose-900 bg-rose-50 dark:bg-rose-950/50 p-3 text-xs text-rose-700 dark:text-rose-300">
          <AlertCircle className="h-4 w-4 shrink-0 mt-0.5" />
          <span>{error}</span>
        </div>
      )}

      {/* Composer with Editable Voice Transcript */}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          void sendMessage();
        }}
        className="rounded-2xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 p-2.5 shadow-sm"
      >
        <textarea
          rows={2}
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey) {
              e.preventDefault();
              void sendMessage();
            }
          }}
          placeholder={t.chat.placeholder}
          className="w-full resize-none bg-transparent px-2 py-1 text-sm text-slate-900 dark:text-slate-100 placeholder:text-slate-400 focus:outline-hidden"
        />
        <div className="flex items-center justify-between gap-2 pt-2 border-t border-slate-100 dark:border-slate-800">
          <VoiceRecorder
            languageHint={responseMode}
            onTranscript={(text) => {
              setInput((prev) => (prev ? `${prev} ${text}` : text));
            }}
            onError={(msg) => setError(msg)}
            labels={{
              record: t.chat.recordVoice,
              stop: t.chat.stopVoice,
              listening: t.chat.listening,
              transcribing: t.chat.transcribing,
            }}
          />
          <button
            type="submit"
            disabled={loading || !input.trim()}
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-blue-700 hover:bg-blue-800 disabled:opacity-50 text-white text-xs font-semibold transition-colors"
          >
            <span>{t.chat.send}</span>
            <Send className="h-3.5 w-3.5" />
          </button>
        </div>
      </form>
    </div>
  );
}

export default function ChatPage() {
  return (
    <Suspense fallback={<div className="p-8 text-sm text-slate-500">Loading chat assistant...</div>}>
      <ChatWorkspaceInner />
    </Suspense>
  );
}
