"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowRight, BookOpen, ExternalLink, FileText, Search } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { I18N } from "@/lib/i18n";
import { usePreferences } from "@/lib/theme-context";
import { SchemeRecord } from "@/lib/types";

export default function SchemesPage() {
  const { language } = usePreferences();
  const t = I18N[language];

  const [schemes, setSchemes] = useState<SchemeRecord[]>([]);
  const [search, setSearch] = useState("");
  const [categoryFilter, setCategoryFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadSchemes = async (q = search, category = categoryFilter) => {
    setLoading(true);
    setError("");
    try {
      const params = new URLSearchParams();
      if (q.trim()) params.set("q", q.trim());
      if (category) params.set("category", category);
      const queryStr = params.toString() ? `?${params.toString()}` : "";
      const data = await apiFetch<SchemeRecord[]>(`/schemes${queryStr}`);
      setSchemes(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load schemes.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadSchemes("", "");
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const categories = Array.from(new Set(schemes.map((s) => s.category).filter(Boolean)));

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 py-6 space-y-6 animate-fade-slide-up">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-white">{t.schemes.title}</h1>
          <p className="text-sm text-slate-600 dark:text-slate-400 mt-1">{t.schemes.subtitle}</p>
        </div>
        <Link
          href="/chat"
          className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-blue-700 hover:bg-blue-800 text-white text-xs font-semibold shrink-0"
        >
          <span>{t.nav.chat}</span>
          <ArrowRight className="h-3.5 w-3.5" />
        </Link>
      </div>

      {/* Search & Filter */}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          void loadSchemes(search, categoryFilter);
        }}
        className="flex flex-col sm:flex-row gap-3"
      >
        <div className="relative flex-1">
          <Search className="h-4 w-4 text-slate-400 absolute left-3.5 top-3" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder={t.schemes.searchPlaceholder}
            className="w-full pl-10 pr-4 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-sm focus:outline-hidden focus:ring-2 focus:ring-blue-600"
          />
        </div>
        <select
          value={categoryFilter}
          onChange={(e) => {
            setCategoryFilter(e.target.value);
            void loadSchemes(search, e.target.value);
          }}
          className="px-3.5 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-sm"
        >
          <option value="">{t.schemes.allCategories}</option>
          {categories.map((cat) => (
            <option key={cat} value={cat}>
              {cat}
            </option>
          ))}
        </select>
        <button
          type="submit"
          className="px-5 py-2.5 rounded-xl bg-slate-900 dark:bg-slate-100 text-white dark:text-slate-900 text-sm font-semibold hover:opacity-90"
        >
          Search
        </button>
      </form>

      {error && (
        <div className="rounded-xl border border-rose-200 dark:border-rose-900 bg-rose-50 dark:bg-rose-950/40 p-4 text-xs text-rose-700 dark:text-rose-300">
          {error}
        </div>
      )}

      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {[1, 2].map((i) => (
            <div
              key={i}
              className="h-44 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 animate-pulse"
            />
          ))}
        </div>
      ) : schemes.length === 0 ? (
        <div className="rounded-2xl border border-dashed border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 p-10 text-center space-y-3">
          <BookOpen className="h-8 w-8 text-slate-400 mx-auto" />
          <h2 className="text-base font-semibold text-slate-800 dark:text-slate-200">
            No schemes extracted yet
          </h2>
          <p className="text-xs text-slate-500 dark:text-slate-400 max-w-md mx-auto">
            Upload official scheme PDFs in the Admin Dashboard and click &ldquo;Extract Scheme&rdquo; to populate verified scheme cards and eligibility checkers.
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          {schemes.map((scheme) => (
            <div
              key={scheme.id}
              className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 shadow-xs hover:shadow-md transition-shadow flex flex-col justify-between gap-4"
            >
              <div>
                <div className="flex flex-wrap items-center justify-between gap-2 mb-2">
                  <span className="px-2.5 py-0.5 rounded-full bg-amber-50 dark:bg-amber-950/60 text-amber-800 dark:text-amber-300 text-[11px] font-semibold uppercase">
                    {scheme.jurisdiction} • {scheme.category}
                  </span>
                  {scheme.source_pages?.length > 0 && (
                    <Link
                      href={`/viewer/${scheme.document_id}?page=${scheme.source_pages[0]}`}
                      className="inline-flex items-center gap-1 text-[11px] font-medium text-blue-700 dark:text-blue-400 hover:underline"
                    >
                      <FileText className="h-3 w-3" />
                      <span>Source PDF</span>
                    </Link>
                  )}
                </div>
                <h2 className="text-lg font-bold text-slate-900 dark:text-white">{scheme.name}</h2>
                <p className="mt-2 text-xs sm:text-sm text-slate-600 dark:text-slate-300 line-clamp-3 leading-relaxed">
                  {scheme.summary}
                </p>
                {scheme.benefits && (
                  <p className="mt-2.5 text-xs font-medium text-emerald-700 dark:text-emerald-400 line-clamp-2">
                    {scheme.benefits}
                  </p>
                )}
              </div>

              <div className="flex flex-wrap items-center justify-between gap-2 pt-3 border-t border-slate-100 dark:border-slate-800">
                <Link
                  href={`/schemes/${scheme.id}`}
                  className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-blue-700 hover:bg-blue-800 text-white text-xs font-semibold transition-colors"
                >
                  <span>View & Check Eligibility</span>
                  <ArrowRight className="h-3.5 w-3.5" />
                </Link>
                {scheme.official_url && (
                  <a
                    href={scheme.official_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex items-center gap-1 text-xs font-medium text-slate-600 dark:text-slate-300 hover:text-blue-700 dark:hover:text-blue-400"
                  >
                    <span>{t.schemes.officialLink}</span>
                    <ExternalLink className="h-3.5 w-3.5" />
                  </a>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
