"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import {
  AlertCircle,
  BookPlus,
  CheckCircle2,
  Database,
  Eye,
  FileWarning,
  Layers,
  Loader2,
  RefreshCw,
  Shield,
  Tag,
  Trash2,
  Upload,
} from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { I18N } from "@/lib/i18n";
import { usePreferences } from "@/lib/theme-context";
import { DocumentCategory, DocumentRecord } from "@/lib/types";

interface AdminStats {
  total_documents: number;
  indexed_documents: number;
  failed_documents: number;
  processing_documents: number;
  total_chunks: number;
  total_users: number;
  total_conversations: number;
  total_schemes: number;
}

export default function AdminDashboardPage() {
  const { user, loading: authLoading } = useAuth();
  const { language } = usePreferences();
  const t = I18N[language];

  const [stats, setStats] = useState<AdminStats | null>(null);
  const [documents, setDocuments] = useState<DocumentRecord[]>([]);
  const [categories, setCategories] = useState<DocumentCategory[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  // Upload form state
  const [file, setFile] = useState<File | null>(null);
  const [title, setTitle] = useState("");
  const [category, setCategory] = useState("government_scheme");
  const [jurisdiction, setJurisdiction] = useState("Central");
  const [docLanguage, setDocLanguage] = useState("en");
  const [publicationDate, setPublicationDate] = useState("");
  const [officialUrl, setOfficialUrl] = useState("");
  const [uploading, setUploading] = useState(false);

  // Category creation state
  const [newCatSlug, setNewCatSlug] = useState("");
  const [newCatName, setNewCatName] = useState("");
  const [newCatDesc, setNewCatDesc] = useState("");

  const loadAdminData = useCallback(async () => {
    if (!user || user.role !== "admin") {
      setLoading(false);
      return;
    }
    setLoading(true);
    setError("");
    try {
      const [statsRes, docsRes, catsRes] = await Promise.all([
        apiFetch<AdminStats>("/admin/stats"),
        apiFetch<DocumentRecord[]>("/admin/documents"),
        apiFetch<DocumentCategory[]>("/admin/categories"),
      ]);
      setStats(statsRes);
      setDocuments(docsRes);
      setCategories(catsRes);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load admin dashboard.");
    } finally {
      setLoading(false);
    }
  }, [user]);

  useEffect(() => {
    if (!authLoading) {
      void loadAdminData();
    }
  }, [authLoading, loadAdminData]);

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file || !title.trim()) return;
    setUploading(true);
    setError("");
    setNotice("");
    try {
      const form = new FormData();
      form.append("file", file);
      form.append("title", title.trim());
      form.append("category", category);
      form.append("jurisdiction", jurisdiction.trim() || "Central");
      form.append("language", docLanguage);
      if (publicationDate) form.append("publication_date", publicationDate);
      if (officialUrl.trim()) form.append("official_url", officialUrl.trim());

      const uploaded = await apiFetch<DocumentRecord>("/admin/documents/upload", {
        method: "POST",
        body: form,
      });
      setFile(null);
      setTitle("");
      setPublicationDate("");
      setOfficialUrl("");
      setNotice(
        uploaded.status === "indexed"
          ? `Uploaded and indexed "${uploaded.title}" successfully.`
          : `Uploaded "${uploaded.title}", but indexing reported: ${uploaded.error_message || uploaded.status}`
      );
      await loadAdminData();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed.");
    } finally {
      setUploading(false);
    }
  };

  const handleReprocess = async (docId: string) => {
    setError("");
    setNotice("");
    try {
      const updated = await apiFetch<DocumentRecord>(`/admin/documents/${docId}/reprocess`, {
        method: "POST",
      });
      setNotice(`Reprocessed "${updated.title}" (v${updated.current_version}) — status: ${updated.status}`);
      await loadAdminData();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Reprocess failed.");
    }
  };

  const handleExtractScheme = async (docId: string) => {
    setError("");
    setNotice("");
    try {
      await apiFetch(`/schemes/admin/extract/${docId}?mode=auto`, { method: "POST" });
      setNotice("Extracted scheme card from document into Government Schemes directory.");
      await loadAdminData();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Scheme extraction failed.");
    }
  };

  const handleDeleteDoc = async (docId: string) => {
    setError("");
    setNotice("");
    try {
      await apiFetch(`/admin/documents/${docId}`, { method: "DELETE" });
      setNotice("Document and associated vector embeddings deleted.");
      await loadAdminData();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Delete failed.");
    }
  };

  const handleCreateCategory = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    try {
      await apiFetch("/admin/categories", {
        method: "POST",
        body: JSON.stringify({
          slug: newCatSlug.trim().toLowerCase(),
          display_name: newCatName.trim(),
          description: newCatDesc.trim(),
        }),
      });
      setNewCatSlug("");
      setNewCatName("");
      setNewCatDesc("");
      await loadAdminData();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create category.");
    }
  };

  if (authLoading || loading) {
    return <div className="p-8 text-sm text-slate-500">Loading Admin Dashboard...</div>;
  }

  if (!user || user.role !== "admin") {
    return (
      <div className="max-w-xl mx-auto px-4 py-16 text-center space-y-4">
        <Shield className="h-10 w-10 text-amber-600 mx-auto" />
        <h1 className="text-xl font-bold text-slate-900 dark:text-white">
          Administrator Authorization Required
        </h1>
        <p className="text-sm text-slate-600 dark:text-slate-400">
          Only authorized administrators can upload, reprocess, or delete official government PDFs.
        </p>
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
    <div className="max-w-7xl mx-auto px-4 sm:px-6 py-6 space-y-6 animate-fade-slide-up">
      <div>
        <h1 className="text-2xl font-bold text-slate-900 dark:text-white flex items-center gap-2">
          <Shield className="h-6 w-6 text-blue-700 dark:text-blue-400" />
          <span>{t.admin.title}</span>
        </h1>
        <p className="text-sm text-slate-600 dark:text-slate-400 mt-1">{t.admin.subtitle}</p>
      </div>

      {/* Stats Grid */}
      {stats && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <StatCard label="Total Documents" value={stats.total_documents} icon={Database} />
          <StatCard label="Indexed PDFs" value={stats.indexed_documents} icon={CheckCircle2} accent="emerald" />
          <StatCard label="Failed / Attention" value={stats.failed_documents} icon={FileWarning} accent="rose" />
          <StatCard label="Active Qdrant Chunks" value={stats.total_chunks} icon={Layers} accent="blue" />
        </div>
      )}

      {error && (
        <div className="flex items-start gap-2 rounded-xl border border-rose-200 dark:border-rose-900 bg-rose-50 dark:bg-rose-950/40 p-3.5 text-xs text-rose-700 dark:text-rose-300">
          <AlertCircle className="h-4 w-4 shrink-0 mt-0.5" />
          <span>{error}</span>
        </div>
      )}
      {notice && (
        <div className="flex items-start gap-2 rounded-xl border border-blue-200 dark:border-blue-900 bg-blue-50 dark:bg-blue-950/40 p-3.5 text-xs text-blue-800 dark:text-blue-200">
          <CheckCircle2 className="h-4 w-4 shrink-0 mt-0.5" />
          <span>{notice}</span>
        </div>
      )}

      {/* Upload Official PDF */}
      <form
        onSubmit={handleUpload}
        className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 sm:p-6 space-y-4 shadow-xs"
      >
        <h2 className="text-base font-bold text-slate-900 dark:text-white flex items-center gap-2">
          <Upload className="h-4 w-4 text-blue-600" />
          <span>{t.admin.uploadPdf}</span>
        </h2>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="md:col-span-2">
            <label className="block text-xs font-semibold mb-1">Document Title *</label>
            <input
              type="text"
              required
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="e.g., PM-KISAN Official Operational Guidelines"
              className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 text-sm"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold mb-1">PDF File *</label>
            <input
              type="file"
              accept="application/pdf,.pdf"
              required
              onChange={(e) => setFile(e.target.files?.[0] || null)}
              className="w-full text-xs file:mr-3 file:py-2 file:px-3 file:rounded-lg file:border-0 file:bg-blue-50 file:text-blue-700 dark:file:bg-blue-950 dark:file:text-blue-300 file:font-semibold"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold mb-1">Category</label>
            <select
              value={category}
              onChange={(e) => setCategory(e.target.value)}
              className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 text-sm"
            >
              {categories.map((cat) => (
                <option key={cat.slug} value={cat.slug}>
                  {cat.display_name}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-xs font-semibold mb-1">Jurisdiction</label>
            <input
              type="text"
              value={jurisdiction}
              onChange={(e) => setJurisdiction(e.target.value)}
              placeholder="Central or State Name"
              className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 text-sm"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold mb-1">Source Language</label>
            <select
              value={docLanguage}
              onChange={(e) => setDocLanguage(e.target.value)}
              className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 text-sm"
            >
              <option value="en">English</option>
              <option value="hi">Hindi</option>
              <option value="te">Telugu</option>
              <option value="multilingual">Multilingual</option>
            </select>
          </div>

          <div>
            <label className="block text-xs font-semibold mb-1">Publication Date</label>
            <input
              type="date"
              value={publicationDate}
              onChange={(e) => setPublicationDate(e.target.value)}
              className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 text-sm"
            />
          </div>

          <div className="md:col-span-2">
            <label className="block text-xs font-semibold mb-1">Official Portal URL (optional)</label>
            <input
              type="url"
              value={officialUrl}
              onChange={(e) => setOfficialUrl(e.target.value)}
              placeholder="https://pmkisan.gov.in"
              className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 text-sm"
            />
          </div>
        </div>

        <button
          type="submit"
          disabled={uploading || !file}
          className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-blue-700 hover:bg-blue-800 disabled:opacity-50 text-white text-xs font-semibold"
        >
          {uploading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Upload className="h-4 w-4" />}
          <span>{uploading ? "Processing & Indexing..." : "Upload & Index PDF"}</span>
        </button>
      </form>

      {/* Documents Table */}
      <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 overflow-hidden shadow-xs">
        <div className="px-5 py-4 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between">
          <h2 className="text-base font-bold text-slate-900 dark:text-white">
            Uploaded Official Documents
          </h2>
          <button
            type="button"
            onClick={() => void loadAdminData()}
            className="inline-flex items-center gap-1.5 text-xs font-semibold text-blue-700 dark:text-blue-400"
          >
            <RefreshCw className="h-3.5 w-3.5" />
            <span>Refresh</span>
          </button>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 dark:bg-slate-800/60 text-slate-600 dark:text-slate-300 uppercase">
              <tr>
                <th className="px-4 py-3">Document</th>
                <th className="px-4 py-3">Category / Jurisdiction</th>
                <th className="px-4 py-3">Version & Chunks</th>
                <th className="px-4 py-3">Status & Diagnostics</th>
                <th className="px-4 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200 dark:divide-slate-800">
              {documents.length === 0 ? (
                <tr>
                  <td colSpan={5} className="px-4 py-8 text-center text-slate-500">
                    No official documents uploaded yet.
                  </td>
                </tr>
              ) : (
                documents.map((doc) => {
                  const activeV = doc.versions?.find((v) => v.is_active);
                  return (
                    <tr key={doc.id} className="hover:bg-slate-50/70 dark:hover:bg-slate-800/30">
                      <td className="px-4 py-3.5">
                        <div className="font-semibold text-slate-900 dark:text-white">{doc.title}</div>
                        <div className="text-[11px] text-slate-500">
                          {doc.publication_date ? `Published ${doc.publication_date}` : "No date"} •{" "}
                          {doc.language.toUpperCase()}
                        </div>
                      </td>
                      <td className="px-4 py-3.5">
                        <span className="font-medium">{doc.category}</span>
                        <div className="text-[11px] text-slate-500">{doc.jurisdiction}</div>
                      </td>
                      <td className="px-4 py-3.5">
                        <div>v{doc.current_version}</div>
                        <div className="text-[11px] text-slate-500">
                          {activeV?.page_count || 0} pages • {activeV?.chunk_count || 0} chunks
                        </div>
                      </td>
                      <td className="px-4 py-3.5 max-w-xs">
                        <span
                          className={`inline-flex px-2 py-0.5 rounded-full font-semibold uppercase text-[10px] ${
                            doc.status === "indexed"
                              ? "bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-300"
                              : doc.status === "failed"
                                ? "bg-rose-100 text-rose-800 dark:bg-rose-950 dark:text-rose-300"
                                : "bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-300"
                          }`}
                        >
                          {doc.status}
                        </span>
                        {doc.error_message && (
                          <p className="mt-1 text-[11px] text-rose-600 dark:text-rose-400 break-words">
                            {doc.error_message}
                          </p>
                        )}
                      </td>
                      <td className="px-4 py-3.5 text-right">
                        <div className="inline-flex flex-wrap justify-end gap-1.5">
                          <Link
                            href={`/viewer/${doc.id}?page=1`}
                            title="View PDF"
                            className="p-1.5 rounded-lg border border-slate-200 dark:border-slate-700 hover:bg-slate-100 dark:hover:bg-slate-800"
                          >
                            <Eye className="h-3.5 w-3.5" />
                          </Link>
                          <button
                            type="button"
                            onClick={() => void handleExtractScheme(doc.id)}
                            title="Extract Scheme Card"
                            className="p-1.5 rounded-lg border border-slate-200 dark:border-slate-700 hover:bg-amber-50 dark:hover:bg-amber-950/40 text-amber-700 dark:text-amber-300"
                          >
                            <BookPlus className="h-3.5 w-3.5" />
                          </button>
                          <button
                            type="button"
                            onClick={() => void handleReprocess(doc.id)}
                            title={t.admin.reprocess}
                            className="p-1.5 rounded-lg border border-slate-200 dark:border-slate-700 hover:bg-blue-50 dark:hover:bg-blue-950/40 text-blue-700 dark:text-blue-400"
                          >
                            <RefreshCw className="h-3.5 w-3.5" />
                          </button>
                          <button
                            type="button"
                            onClick={() => void handleDeleteDoc(doc.id)}
                            title={t.admin.deleteDoc}
                            className="p-1.5 rounded-lg border border-slate-200 dark:border-slate-700 hover:bg-rose-50 dark:hover:bg-rose-950/40 text-rose-600"
                          >
                            <Trash2 className="h-3.5 w-3.5" />
                          </button>
                        </div>
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Category Management */}
      <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 space-y-4">
        <h2 className="text-base font-bold text-slate-900 dark:text-white flex items-center gap-2">
          <Tag className="h-4 w-4 text-indigo-600" />
          <span>{t.admin.categories}</span>
        </h2>

        <div className="flex flex-wrap gap-2">
          {categories.map((cat) => (
            <span
              key={cat.id}
              className="inline-flex items-center gap-2 px-3 py-1.5 rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 text-xs"
            >
              <span className="font-semibold">{cat.display_name}</span>
              <span className="text-slate-400">({cat.slug})</span>
            </span>
          ))}
        </div>

        <form onSubmit={handleCreateCategory} className="grid grid-cols-1 sm:grid-cols-4 gap-2.5 pt-2">
          <input
            type="text"
            required
            pattern="^[a-z0-9_]+$"
            value={newCatSlug}
            onChange={(e) => setNewCatSlug(e.target.value)}
            placeholder="slug_name"
            className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 text-xs"
          />
          <input
            type="text"
            required
            value={newCatName}
            onChange={(e) => setNewCatName(e.target.value)}
            placeholder="Display Name"
            className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 text-xs"
          />
          <input
            type="text"
            value={newCatDesc}
            onChange={(e) => setNewCatDesc(e.target.value)}
            placeholder="Description"
            className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 text-xs"
          />
          <button
            type="submit"
            className="px-4 py-2 rounded-xl bg-slate-900 dark:bg-slate-100 text-white dark:text-slate-900 text-xs font-semibold"
          >
            Add Category
          </button>
        </form>
      </div>
    </div>
  );
}

function StatCard({
  label,
  value,
  icon: Icon,
  accent = "slate",
}: {
  label: string;
  value: number;
  icon: React.ComponentType<{ className?: string }>;
  accent?: "slate" | "emerald" | "rose" | "blue";
}) {
  const colors = {
    slate: "text-slate-700 dark:text-slate-300 bg-slate-100 dark:bg-slate-800",
    emerald: "text-emerald-700 dark:text-emerald-300 bg-emerald-50 dark:bg-emerald-950/60",
    rose: "text-rose-700 dark:text-rose-300 bg-rose-50 dark:bg-rose-950/60",
    blue: "text-blue-700 dark:text-blue-300 bg-blue-50 dark:bg-blue-950/60",
  };
  return (
    <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 shadow-xs flex items-center justify-between">
      <div>
        <p className="text-xs font-medium text-slate-500 dark:text-slate-400">{label}</p>
        <p className="mt-1 text-2xl font-bold text-slate-900 dark:text-white">{value}</p>
      </div>
      <div className={`p-2.5 rounded-xl ${colors[accent]}`}>
        <Icon className="h-5 w-5" />
      </div>
    </div>
  );
}
