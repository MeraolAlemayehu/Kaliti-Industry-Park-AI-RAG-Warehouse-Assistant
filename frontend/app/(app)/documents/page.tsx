"use client";

import Link from "next/link";
import { useCallback, useEffect, useRef, useState, type FormEvent } from "react";
import { Trash2, Upload } from "lucide-react";
import { Alert, Button, Card, EmptyState, Field, Input, PageHeader, Select, StatusBadge, Textarea } from "@/components/ui";
import { ApiError, api, API_URL, getToken } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import type { DocumentItem } from "@/types";

const CATEGORIES = ["general", "operations", "safety", "inventory", "receiving", "dispatch", "policy", "other"];

export default function DocumentsPage() {
  const { user } = useAuth();
  const [docs, setDocs] = useState<DocumentItem[]>([]);
  const [q, setQ] = useState("");
  const [status, setStatus] = useState("");
  const [category, setCategory] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [uploading, setUploading] = useState(false);
  const fileRef = useRef<HTMLInputElement>(null);

  const load = useCallback(async () => {
    const params = new URLSearchParams();
    if (q) params.set("q", q);
    if (status) params.set("status", status);
    if (category) params.set("category", category);
    try {
      setDocs(await api<DocumentItem[]>(`/documents?${params}`));
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not load documents.");
    }
  }, [q, status, category]);

  useEffect(() => { load(); }, [load]);

  // Poll while any document is still being processed.
  useEffect(() => {
    if (!docs.some((d) => d.status === "pending" || d.status === "processing")) return;
    const t = setInterval(load, 3000);
    return () => clearInterval(t);
  }, [docs, load]);

  async function upload(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = e.currentTarget;
    const data = new FormData(form);
    const files = fileRef.current?.files;
    if (!files || files.length === 0) return setError("Choose at least one file.");
    setUploading(true);
    setError(null);
    setNotice(null);
    const body = new FormData();
    Array.from(files).forEach((f) => body.append("files", f));
    body.set("category", String(data.get("category") ?? "general"));
    body.set("description", String(data.get("description") ?? ""));
    body.set("visibility", String(data.get("visibility") ?? "organization"));
    try {
      const res = await fetch(`${API_URL}/documents`, {
        method: "POST", body, headers: { Authorization: `Bearer ${getToken()}` },
      });
      const payload = await res.json();
      if (!res.ok) throw new Error(payload.detail ?? "Upload failed");
      setNotice(`${payload.length} file(s) uploaded. Processing has started.`);
      form.reset();
      load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setUploading(false);
    }
  }

  async function remove(d: DocumentItem) {
    if (!window.confirm(`Delete "${d.title}"? Its text and embeddings will be removed.`)) return;
    try {
      await api(`/documents/${d.id}`, { method: "DELETE" });
      load();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Delete failed");
    }
  }

  return (
    <div className="space-y-6">
      <PageHeader title="Documents" description="Upload PDF, DOCX, TXT, or CSV files for the assistant to search." />
      {error && <Alert>{error}</Alert>}
      {notice && <Alert kind="success">{notice}</Alert>}

      <Card className="p-5">
        <h2 className="mb-4 flex items-center gap-2 font-semibold"><Upload className="h-4 w-4" /> Upload</h2>
        <form onSubmit={upload} className="grid gap-4 md:grid-cols-2">
          <Field label="Files" hint="Up to 20 files, 20 MB each.">
            <input ref={fileRef} type="file" multiple accept=".pdf,.docx,.txt,.csv" className="text-sm file:mr-3 file:rounded-md file:border-0 file:bg-slate-100 file:px-3 file:py-2" />
          </Field>
          <Field label="Category">
            <Select name="category" defaultValue="general">{CATEGORIES.map((c) => <option key={c} value={c}>{c}</option>)}</Select>
          </Field>
          <Field label="Description (optional)">
            <Textarea name="description" rows={2} maxLength={2000} />
          </Field>
          <div className="space-y-4">
            {user?.role === "admin" && (
              <Field label="Visibility">
                <Select name="visibility" defaultValue="organization">
                  <option value="organization">Organization only</option>
                  {user.organization_id === null && <option value="shared">Shared park-wide</option>}
                </Select>
              </Field>
            )}
            <Button type="submit" disabled={uploading}>{uploading ? "Uploading…" : "Upload files"}</Button>
          </div>
        </form>
      </Card>

      <Card>
        <div className="grid gap-3 border-b border-slate-200 p-4 md:grid-cols-4">
          <Input aria-label="Search by title" placeholder="Search by title" value={q} onChange={(e) => setQ(e.target.value)} />
          <Select aria-label="Filter by status" value={status} onChange={(e) => setStatus(e.target.value)}>
            <option value="">All statuses</option>
            <option value="ready">Ready</option><option value="pending">Pending</option>
            <option value="processing">Processing</option><option value="failed">Failed</option>
          </Select>
          <Select aria-label="Filter by category" value={category} onChange={(e) => setCategory(e.target.value)}>
            <option value="">All categories</option>
            {CATEGORIES.map((c) => <option key={c} value={c}>{c}</option>)}
          </Select>
        </div>
        {docs.length === 0 ? <div className="p-4"><EmptyState>No documents match these filters.</EmptyState></div> : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-500">
                <tr><th className="px-4 py-2.5">Title</th><th className="px-4 py-2.5">Category</th><th className="px-4 py-2.5">Type</th><th className="px-4 py-2.5">Scope</th><th className="px-4 py-2.5">Status</th><th className="px-4 py-2.5"><span className="sr-only">Actions</span></th></tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {docs.map((d) => (
                  <tr key={d.id} className="hover:bg-slate-50">
                    <td className="px-4 py-3"><Link href={`/documents/${d.id}`} className="font-medium text-brand-700 hover:underline">{d.title}</Link>
                      {d.processing_error && <div className="mt-0.5 text-xs text-red-700">{d.processing_error}</div>}</td>
                    <td className="px-4 py-3 capitalize">{d.category}</td>
                    <td className="px-4 py-3 uppercase">{d.file_type}</td>
                    <td className="px-4 py-3">{d.visibility === "shared" ? "Park-wide" : "Organization"}</td>
                    <td className="px-4 py-3"><StatusBadge status={d.status} /></td>
                    <td className="px-4 py-3 text-right">
                      <button aria-label={`Delete ${d.title}`} onClick={() => remove(d)} className="rounded p-1.5 text-slate-500 hover:bg-red-50 hover:text-red-700"><Trash2 className="h-4 w-4" /></button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>
    </div>
  );
}
