"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import { Alert, Card, PageHeader, StatusBadge } from "@/components/ui";
import { ApiError, api } from "@/lib/api";
import type { DocumentItem } from "@/types";

interface Chunk { id: number; chunk_index: number; content: string }

export default function DocumentDetailPage() {
  const { id } = useParams<{ id: string }>();
  const [doc, setDoc] = useState<DocumentItem | null>(null);
  const [chunks, setChunks] = useState<Chunk[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([api<DocumentItem>(`/documents/${id}`), api<Chunk[]>(`/documents/${id}/chunks`)])
      .then(([d, c]) => { setDoc(d); setChunks(c); })
      .catch((err) => setError(err instanceof ApiError && err.status === 404 ? "Document not found or not accessible." : "Could not load document."));
  }, [id]);

  if (error) return <Alert>{error}</Alert>;
  if (!doc) return <div className="text-sm text-slate-500">Loading…</div>;

  return (
    <div className="space-y-6">
      <Link href="/documents" className="text-sm text-brand-600 hover:underline">← Documents</Link>
      <PageHeader title={doc.title} description={doc.description || undefined} action={<StatusBadge status={doc.status} />} />
      <Card className="grid gap-4 p-5 text-sm sm:grid-cols-3">
        <div><div className="text-slate-500">File</div>{doc.original_filename}</div>
        <div><div className="text-slate-500">Type</div><span className="uppercase">{doc.file_type}</span> · {(doc.size_bytes / 1024).toFixed(1)} KB</div>
        <div><div className="text-slate-500">Category</div><span className="capitalize">{doc.category}</span></div>
        <div><div className="text-slate-500">Scope</div>{doc.visibility === "shared" ? "Park-wide" : "Organization"}</div>
        <div><div className="text-slate-500">Uploaded</div>{new Date(doc.created_at).toLocaleString()}</div>
        <div><div className="text-slate-500">Version</div>{doc.version}</div>
      </Card>
      {doc.processing_error && <Alert>Processing failed: {doc.processing_error}</Alert>}
      <Card className="p-5">
        <h2 className="mb-3 font-semibold">Indexed sections ({chunks.length})</h2>
        {doc.status !== "ready" && <p className="text-sm text-slate-500">Sections appear here once processing completes.</p>}
        <ol className="space-y-3">
          {chunks.map((c) => (
            <li key={c.id} className="rounded-md border border-slate-200 p-3 text-sm">
              <div className="mb-1 text-xs font-medium text-slate-500">Section {c.chunk_index + 1}</div>
              <p className="whitespace-pre-wrap text-slate-700">{c.content}</p>
            </li>
          ))}
        </ol>
      </Card>
    </div>
  );
}
