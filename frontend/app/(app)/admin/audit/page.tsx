"use client";

import { useEffect, useState } from "react";
import { Alert, Card, Input, PageHeader } from "@/components/ui";
import { ApiError, api } from "@/lib/api";
import type { AuditEntry } from "@/types";

export default function AuditPage() {
  const [entries, setEntries] = useState<AuditEntry[]>([]);
  const [action, setAction] = useState("");
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const params = new URLSearchParams({ limit: "100" });
    if (action) params.set("action", action);
    api<AuditEntry[]>(`/admin/audit-logs?${params}`)
      .then((e) => { setEntries(e); setError(null); })
      .catch((err) => setError(err instanceof ApiError ? err.message : "Could not load audit log."));
  }, [action]);

  return (
    <div className="space-y-6">
      <PageHeader title="Audit log" description="Logins, uploads, deletions, permission changes, and AI queries. Document and question text is never stored here." />
      {error && <Alert>{error}</Alert>}
      <Input aria-label="Filter by action prefix" placeholder="Filter by action, e.g. document. or auth." value={action} onChange={(e) => setAction(e.target.value)} className="md:max-w-sm" />
      <Card className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-500">
            <tr><th className="px-4 py-2.5">When</th><th className="px-4 py-2.5">Actor</th><th className="px-4 py-2.5">Action</th><th className="px-4 py-2.5">Target</th><th className="px-4 py-2.5">Details</th></tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {entries.map((e) => (
              <tr key={e.id}>
                <td className="whitespace-nowrap px-4 py-2.5">{new Date(e.created_at).toLocaleString()}</td>
                <td className="px-4 py-2.5">{e.actor_id ?? "—"}</td>
                <td className="px-4 py-2.5 font-mono text-xs">{e.action}</td>
                <td className="px-4 py-2.5">{e.target_type ? `${e.target_type} #${e.target_id}` : "—"}</td>
                <td className="px-4 py-2.5 font-mono text-xs text-slate-500">{e.details ? JSON.stringify(e.details) : ""}</td>
              </tr>
            ))}
          </tbody>
        </table>
        {entries.length === 0 && !error && <p className="p-4 text-sm text-slate-500">No entries.</p>}
      </Card>
    </div>
  );
}
