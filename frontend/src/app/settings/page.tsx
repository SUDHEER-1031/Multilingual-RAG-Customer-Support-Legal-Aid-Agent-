"use client";

import React, { useEffect, useState } from "react";
import { Activity, CheckCircle2, Save, Settings as SettingsIcon } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { I18N } from "@/lib/i18n";
import { usePreferences } from "@/lib/theme-context";
import { HealthResponse, SupportedLanguage, ThemeMode } from "@/lib/types";

export default function SettingsPage() {
  const { user, refreshUser } = useAuth();
  const { language, setLanguage, theme, setTheme, ttsEnabled, setTtsEnabled } = usePreferences();
  const t = I18N[language];

  const [fullName, setFullName] = useState(user?.full_name || "");
  const [savedBanner, setSavedBanner] = useState(false);
  const [error, setError] = useState("");
  const [health, setHealth] = useState<HealthResponse | null>(null);

  useEffect(() => {
    if (user?.full_name) setFullName(user.full_name);
  }, [user]);

  useEffect(() => {
    (async () => {
      try {
        const res = await apiFetch<HealthResponse>("/health");
        setHealth(res);
      } catch {
        // ignore if backend offline
      }
    })();
  }, []);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSavedBanner(false);
    setError("");

    if (user) {
      try {
        await apiFetch("/auth/preferences", {
          method: "PATCH",
          body: JSON.stringify({
            full_name: fullName.trim() || undefined,
            preferred_language: language,
            preferred_theme: theme,
            tts_enabled: ttsEnabled,
          }),
        });
        await refreshUser();
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to persist preferences to account.");
        return;
      }
    }
    setSavedBanner(true);
  };

  return (
    <div className="max-w-3xl mx-auto px-4 sm:px-6 py-6 space-y-6 animate-fade-slide-up">
      <div>
        <h1 className="text-2xl font-bold text-slate-900 dark:text-white flex items-center gap-2">
          <SettingsIcon className="h-6 w-6 text-blue-700 dark:text-blue-400" />
          <span>{t.settings.title}</span>
        </h1>
        <p className="text-sm text-slate-600 dark:text-slate-400 mt-1">{t.settings.subtitle}</p>
      </div>

      {savedBanner && (
        <div className="flex items-center gap-2 rounded-xl border border-emerald-200 dark:border-emerald-900 bg-emerald-50 dark:bg-emerald-950/40 p-3 text-xs text-emerald-800 dark:text-emerald-200">
          <CheckCircle2 className="h-4 w-4" />
          <span>{t.settings.saved}</span>
        </div>
      )}

      {error && (
        <div className="rounded-xl border border-rose-200 dark:border-rose-900 bg-rose-50 dark:bg-rose-950/40 p-3 text-xs text-rose-700 dark:text-rose-300">
          {error}
        </div>
      )}

      <form
        onSubmit={handleSave}
        className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 space-y-5 shadow-xs"
      >
        {user && (
          <div>
            <label className="block text-xs font-semibold mb-1.5">Display Name</label>
            <input
              type="text"
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 text-sm"
            />
          </div>
        )}

        <div>
          <label className="block text-xs font-semibold mb-1.5">{t.settings.languagePref}</label>
          <select
            value={language}
            onChange={(e) => setLanguage(e.target.value as SupportedLanguage)}
            className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 text-sm"
          >
            <option value="en">English</option>
            <option value="hi">हिन्दी (Hindi)</option>
            <option value="te">తెలుగు (Telugu)</option>
          </select>
        </div>

        <div>
          <label className="block text-xs font-semibold mb-1.5">{t.settings.themePref}</label>
          <select
            value={theme}
            onChange={(e) => setTheme(e.target.value as ThemeMode)}
            className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 text-sm"
          >
            <option value="light">Light</option>
            <option value="dark">Dark</option>
            <option value="system">System Default</option>
          </select>
        </div>

        <label className="flex items-center justify-between gap-4 rounded-xl border border-slate-200 dark:border-slate-800 p-3.5 cursor-pointer">
          <div>
            <div className="text-sm font-semibold text-slate-900 dark:text-white">
              {t.settings.ttsPref}
            </div>
            <div className="text-xs text-slate-500">
              Show audio playback button on assistant answers (uses OpenAI TTS or browser speech synthesis).
            </div>
          </div>
          <input
            type="checkbox"
            checked={ttsEnabled}
            onChange={(e) => setTtsEnabled(e.target.checked)}
            className="h-4 w-4 accent-blue-700"
          />
        </label>

        <button
          type="submit"
          className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-blue-700 hover:bg-blue-800 text-white text-xs font-semibold"
        >
          <Save className="h-4 w-4" />
          <span>{t.settings.save}</span>
        </button>
      </form>

      {/* Backend Service Readiness */}
      <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 space-y-3">
        <h2 className="text-sm font-bold text-slate-900 dark:text-white flex items-center gap-2">
          <Activity className="h-4 w-4 text-emerald-600" />
          <span>Backend Integration Diagnostics</span>
        </h2>
        {!health ? (
          <p className="text-xs text-slate-500">
            Could not reach FastAPI backend at configured API URL. Start backend server to view live diagnostics.
          </p>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
            <div className="rounded-xl bg-slate-50 dark:bg-slate-800/60 p-3">
              <div className="text-slate-500">Database ({health.database.dialect})</div>
              <div className="font-bold mt-0.5 capitalize">{health.database.status}</div>
            </div>
            <div className="rounded-xl bg-slate-50 dark:bg-slate-800/60 p-3">
              <div className="text-slate-500">Qdrant Vector Store</div>
              <div className="font-bold mt-0.5">{health.vector_store.mode}</div>
            </div>
            <div className="rounded-xl bg-slate-50 dark:bg-slate-800/60 p-3">
              <div className="text-slate-500">OpenAI API</div>
              <div className="font-bold mt-0.5">
                {health.ai.openai_configured ? `Configured (${health.ai.chat_model})` : "Key Not Set"}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
