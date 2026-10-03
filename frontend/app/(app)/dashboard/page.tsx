"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { Card, EmptyState, PageHeader, StatusBadge, Alert } from "@/components/ui";
import { api } from "@/lib/api";
import type { Stats } from "@/types";

function Metric({ label, value }: { label: string; value: number }) {
  return (
    <Card className="p-5">
      <div className="text-sm text-slate-500">{label}</div>
      <div className="mt-1 text-3xl font-semibold tabular-nums">{value}</div>
    </Card>
  );
}

export default function DashboardPage() {
  const [stats, setStats] = useState<Stats | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api<Stats>("/dashboard/stats").then(setStats).catch(() => setError("Could not load dashboard statistics."));
  }, []);

  return (
    <div>
      <PageHeader title="Dashboard" description="Live figures from the database for your organization." />
      {error && <Alert>{error}</Alert>}
      {stats && (
        <>
          <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
            <Metric label="Users" value={stats.total_users} />
            <Metric label="Organizations" value={stats.total_organizations} />
            <Metric label="Documents" value={stats.total_documents} />
            <Metric label="Processed" value={stats.processed_documents} />
            <Metric label="Pending" value={stats.pending_documents} />
            <Metric label="Failed" value={stats.failed_documents} />
          </div>
          <div className="mt-6 grid gap-6 lg:grid-cols-2">
            <Card className="p-5">
              <div className="mb-3 flex items-center justify-between">
                <h2 className="font-semibold">Recent documents</h2>
                <Link href="/documents" className="text-sm text-brand-600 hover:underline">View all</Link>
              </div>
              {stats.recent_documents.length === 0 ? <EmptyState>No documents yet.</EmptyState> : (
                <ul className="divide-y divide-slate-100">
                  {stats.recent_documents.map((d) => (
                    <li key={d.id} className="flex items-center justify-between py-2.5 text-sm">
                      <Link href={`/documents/${d.id}`} className="truncate hover:underline">{d.title}</Link>
                      <StatusBadge status={d.status} />
                    </li>
                  ))}
                </ul>
              )}
            </Card>
            <Card className="p-5">
              <div className="mb-3 flex items-center justify-between">
                <h2 className="font-semibold">Recent conversations</h2>
                <Link href="/assistant" className="text-sm text-brand-600 hover:underline">Open assistant</Link>
              </div>
              {stats.recent_conversations.length === 0 ? <EmptyState>No conversations yet.</EmptyState> : (
                <ul className="divide-y divide-slate-100">
                  {stats.recent_conversations.map((c) => (
                    <li key={c.id} className="py-2.5 text-sm">
                      <Link href={`/assistant?c=${c.id}`} className="hover:underline">{c.title}</Link>
                    </li>
                  ))}
                </ul>
              )}
            </Card>
          </div>
        </>
      )}
    </div>
  );
}
