"use client";

import React, { Suspense, useEffect, useState } from "react";
import Link from "next/link";
import { useParams, useSearchParams } from "next/navigation";
import {
  ArrowLeft,
  ChevronLeft,
  ChevronRight,
  Download,
  ExternalLink,
  FileText,
} from "lucide-react";
import { API_BASE_URL, apiFetch } from "@/lib/api";
import { DocumentRecord } from "@/lib/types";

interface DocumentDetail extends DocumentRecord {
  page_count: number;
  pages: Array<{ page_number: number; text: string }>;
}

function ViewerInner() {
  const params = useParams<{ id: string }>();
  const searchParams = useSearchParams();
  const docId = params?.id;
  const initialPage = Math.max(1, Number(searchParams.get("page") || "1") || 1);

  const [doc, setDoc] = useState<DocumentDetail | null>(null);
  const [currentPage, setCurrentPage] = useState<number>(initialPage);
  const [viewMode, setViewMode] = useState<"split" | "pdf" | "text">("split");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!docId) return;
    let cancelled = false;
    (async () => {
      try {
        const detail = await apiFetch<DocumentDetail>(`/documents/${docId}`);
        if (!cancelled) {
          setDoc(detail);
          setCurrentPage(Math.min(Math.max(1, initialPage), Math.max(1, detail.page_count)));
        }
      } catch (err) {
        if (!cancelled) {
          setError(err instanceof Error ? err.message : "Failed to load document.");
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [docId, initialPage]);

  if (loading) {
    return <div className="p-8 text-sm text-slate-500">Loading PDF Document Viewer...</div>;
  }

  if (error || !doc) {
    return (
      <div className="max-w-3xl mx-auto p-6">
        <div className="rounded-xl border border-rose-200 dark:border-rose-900 bg-rose-50 dark:bg-rose-950/40 p-4 text-sm text-rose-700 dark:text-rose-300">
          {error || "Document not found."}
        </div>
      </div>
    );
  }

  const pdfStreamUrl = `${API_BASE_URL}/documents/${doc.id}/file#page=${currentPage}`;
  const currentPageObj = doc.pages.find((p) => p.page_number === currentPage);

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 py-5 space-y-4 animate-fade-slide-up">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="space-y-1">
          <Link
            href="/chat"
            className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-600 dark:text-slate-300 hover:text-blue-700"
          >
            <ArrowLeft className="h-3.5 w-3.5" />
            <span>Back to Assistant</span>
          </Link>
          <h1 className="text-xl font-bold text-slate-900 dark:text-white flex items-center gap-2">
            <FileText className="h-5 w-5 text-blue-700 dark:text-blue-400" />
            <span>{doc.title}</span>
          </h1>
          <div className="flex flex-wrap items-center gap-3 text-xs text-slate-500">
            <span>Category: {doc.category}</span>
            <span>Jurisdiction: {doc.jurisdiction}</span>
            <span>Version: v{doc.current_version}</span>
            {doc.publication_date && <span>Published: {doc.publication_date}</span>}
            {doc.official_url && (
              <a
                href={doc.official_url}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-1 text-blue-700 dark:text-blue-400 hover:underline"
              >
                <span>Official Source</span>
                <ExternalLink className="h-3 w-3" />
              </a>
            )}
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <div className="inline-flex rounded-xl border border-slate-200 dark:border-slate-700 p-1 bg-white dark:bg-slate-900 text-xs">
            {(["split", "pdf", "text"] as const).map((mode) => (
              <button
                key={mode}
                type="button"
                onClick={() => setViewMode(mode)}
                className={`px-2.5 py-1 rounded-lg font-medium capitalize ${
                  viewMode === mode
                    ? "bg-blue-700 text-white"
                    : "text-slate-600 dark:text-slate-300"
                }`}
              >
                {mode}
              </button>
            ))}
          </div>
          <a
            href={`${API_BASE_URL}/documents/${doc.id}/file`}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-xs font-semibold hover:bg-slate-100 dark:hover:bg-slate-800"
          >
            <Download className="h-3.5 w-3.5" />
            <span>Open Raw PDF</span>
          </a>
        </div>
      </div>

      {/* Page Controls */}
      <div className="flex items-center justify-between rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 px-4 py-2.5 text-xs">
        <button
          type="button"
          disabled={currentPage <= 1}
          onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
          className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg border border-slate-200 dark:border-slate-700 disabled:opacity-40"
        >
          <ChevronLeft className="h-3.5 w-3.5" />
          <span>Previous</span>
        </button>

        <div className="flex items-center gap-2 font-semibold text-slate-700 dark:text-slate-200">
          <span>
            Page {currentPage} of {doc.page_count || 1}
          </span>
        </div>

        <button
          type="button"
          disabled={currentPage >= doc.page_count}
          onClick={() => setCurrentPage((p) => Math.min(doc.page_count, p + 1))}
          className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg border border-slate-200 dark:border-slate-700 disabled:opacity-40"
        >
          <span>Next</span>
          <ChevronRight className="h-3.5 w-3.5" />
        </button>
      </div>

      {/* Viewer Grid */}
      <div
        className={`grid gap-4 ${
          viewMode === "split" ? "grid-cols-1 lg:grid-cols-2" : "grid-cols-1"
        }`}
      >
        {(viewMode === "split" || viewMode === "pdf") && (
          <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 overflow-hidden h-[70vh]">
            <iframe
              key={pdfStreamUrl}
              src={pdfStreamUrl}
              title={doc.title}
              className="w-full h-full border-0"
            />
          </div>
        )}

        {(viewMode === "split" || viewMode === "text") && (
          <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 h-[70vh] overflow-y-auto space-y-3">
            <div className="text-xs font-bold uppercase tracking-wider text-blue-700 dark:text-blue-400">
              Extracted Text — Page {currentPage}
            </div>
            <pre className="whitespace-pre-wrap font-sans text-xs sm:text-sm text-slate-800 dark:text-slate-200 leading-relaxed">
              {currentPageObj?.text || "No text extracted on this page."}
            </pre>
          </div>
        )}
      </div>
    </div>
  );
}

export default function DocumentViewerPage() {
  return (
    <Suspense fallback={<div className="p-8 text-sm text-slate-500">Loading document viewer...</div>}>
      <ViewerInner />
    </Suspense>
  );
}
