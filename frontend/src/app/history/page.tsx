"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowRight, History as HistoryIcon, MessageSquare, Trash2 } from "lucide-react";
import { ChatMessageCard } from "@/components/chat/ChatMessageCard";
import { apiFetch } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { I18N } from "@/lib/i18n";
import { usePreferences } from "@/lib/theme-context";
import { ConversationDetail, ConversationSummary } from "@/lib/types";

export default function HistoryPage() {
  const { user, loading: authLoading } = useAuth();
  const { language, ttsEnabled } = usePreferences();
  const t = I18N[language];

  const [conversations, setConversations] = useState<ConversationSummary[]>([]);
  const [selected, setSelected] = useState<ConversationDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchHistory = async () => {
    setLoading(true);
    try {
      const list = await apiFetch<ConversationSummary[]>("/history/conversations");
      setConversations(list);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load chat history.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (!authLoading && user) {
      void fetchHistory();
    } else if (!authLoading) {
      setLoading(false);
    }
  }, [authLoading, user]);

  const openDetail = async (id: string) => {
    try {
      const detail = await apiFetch<ConversationDetail>(`/history/conversations/${id}`);
      setSelected(detail);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load conversation.");
    }
  };

  const deleteConv = async (id: string) => {
    try {
      await apiFetch(`/history/conversations/${id}`, { method: "DELETE" });
      setConversations((prev) => prev.filter((c) => c.id !== id));
      if (selected?.id === id) setSelected(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to delete conversation.");
    }
  };

  if (!authLoading && !user) {
    return (
      <div className="max-w-xl mx-auto px-4 py-16 text-center space-y-4">
        <HistoryIcon className="h-10 w-10 text-blue-600 mx-auto" />
        <h1 className="text-xl font-bold">{t.history.title}</h1>
        <p className="text-sm text-slate-500">Sign in to view your saved multilingual chat history.</p>
        <Link
          href="/login"
          className="inline-flex px-4 py-2 rounded-xl bg-blue-700 text-white text-xs font-semibold"
        >
          {t.nav.login}
        </Link>
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 py-6 space-y-6 animate-fade-slide-up">
      <div>
        <h1 className="text-2xl font-bold text-slate-900 dark:text-white">{t.history.title}</h1>
        <p className="text-sm text-slate-600 dark:text-slate-400 mt-1">{t.history.subtitle}</p>
      </div>

      {error && (
        <div className="rounded-xl border border-rose-200 dark:border-rose-900 bg-rose-50 dark:bg-rose-950/40 p-3 text-xs text-rose-700 dark:text-rose-300">
          {error}
        </div>
      )}

      {loading ? (
        <div className="text-sm text-slate-500">Loading history...</div>
      ) : conversations.length === 0 ? (
        <div className="rounded-2xl border border-dashed border-slate-300 dark:border-slate-700 p-10 text-center space-y-3 bg-white dark:bg-slate-900">
          <MessageSquare className="h-8 w-8 text-slate-400 mx-auto" />
          <p className="text-sm text-slate-600 dark:text-slate-400">{t.history.empty}</p>
          <Link
            href="/chat"
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-blue-700 text-white text-xs font-semibold"
          >
            <span>{t.nav.chat}</span>
            <ArrowRight className="h-3.5 w-3.5" />
          </Link>
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="space-y-2.5">
            {conversations.map((conv) => (
              <div
                key={conv.id}
                onClick={() => void openDetail(conv.id)}
                className={`cursor-pointer rounded-2xl border p-4 transition-colors ${
                  selected?.id === conv.id
                    ? "border-blue-600 bg-blue-50/50 dark:bg-blue-950/30"
                    : "border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 hover:border-slate-300"
                }`}
              >
                <div className="flex items-start justify-between gap-2">
                  <h2 className="text-sm font-semibold text-slate-900 dark:text-white line-clamp-2">
                    {conv.title}
                  </h2>
                  <button
                    type="button"
                    onClick={(e) => {
                      e.stopPropagation();
                      void deleteConv(conv.id);
                    }}
                    title={t.history.deleteChat}
                    className="p-1 text-slate-400 hover:text-rose-600"
                  >
                    <Trash2 className="h-3.5 w-3.5" />
                  </button>
                </div>
                <div className="mt-2 flex items-center justify-between text-[11px] text-slate-500">
                  <span className="uppercase font-semibold">
                    {conv.module} • {conv.language}
                  </span>
                  <span>{conv.message_count || 0} msgs</span>
                </div>
              </div>
            ))}
          </div>

          <div className="lg:col-span-2 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 space-y-4">
            {!selected ? (
              <div className="py-16 text-center text-sm text-slate-500">
                Select a conversation on the left to inspect messages and citations.
              </div>
            ) : (
              <>
                <div className="flex items-center justify-between pb-3 border-b border-slate-200 dark:border-slate-800">
                  <h3 className="text-base font-bold text-slate-900 dark:text-white truncate">
                    {selected.title}
                  </h3>
                  <Link
                    href={`/chat?conversation=${selected.id}`}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-blue-700 text-white text-xs font-semibold shrink-0"
                  >
                    <span>{t.history.openChat}</span>
                    <ArrowRight className="h-3.5 w-3.5" />
                  </Link>
                </div>
                <div className="space-y-4 max-h-[65vh] overflow-y-auto pr-1">
                  {selected.messages.map((m) => (
                    <ChatMessageCard
                      key={m.id}
                      message={m}
                      uiLanguage={language}
                      ttsEnabled={ttsEnabled}
                    />
                  ))}
                </div>
              </>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
