"use client";

import { useEffect, useState, type FormEvent } from "react";
import { Alert, Button, Card, Field, Input, PageHeader, Textarea } from "@/components/ui";
import { ApiError, api, json } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import type { Organization } from "@/types";

export default function OrganizationsPage() {
  const { user } = useAuth();
  const isPlatform = user?.role === "admin" && user.organization_id === null;
  const [orgs, setOrgs] = useState<Organization[]>([]);
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [error, setError] = useState<string | null>(null);

  const load = () => api<Organization[]>("/admin/organizations").then(setOrgs).catch((e) => setError(e instanceof ApiError ? e.message : "Could not load organizations."));
  useEffect(() => { load(); }, []);

  async function create(e: FormEvent) {
    e.preventDefault();
    setError(null);
    try {
      await api("/admin/organizations", json({ name, description }));
      setName(""); setDescription("");
      load();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not create organization.");
    }
  }

  async function toggle(o: Organization) {
    await api(`/admin/organizations/${o.id}`, { method: "PATCH", body: JSON.stringify({ is_active: !o.is_active }) });
    load();
  }

  return (
    <div className="space-y-6">
      <PageHeader title="Organizations" description="Tenants whose private documents and members are isolated from one another." />
      {error && <Alert>{error}</Alert>}
      {isPlatform && (
        <Card className="p-5">
          <h2 className="mb-3 font-semibold">Create organization</h2>
          <form onSubmit={create} className="grid gap-3 md:grid-cols-2">
            <Field label="Name"><Input required minLength={2} value={name} onChange={(e) => setName(e.target.value)} /></Field>
            <Field label="Description"><Textarea rows={1} value={description} onChange={(e) => setDescription(e.target.value)} /></Field>
            <div><Button type="submit">Create</Button></div>
          </form>
        </Card>
      )}
      <Card>
        <ul className="divide-y divide-slate-100">
          {orgs.map((o) => (
            <li key={o.id} className="flex flex-wrap items-center justify-between gap-3 p-4">
              <div>
                <div className="font-medium">{o.name}</div>
                <div className="text-sm text-slate-500">{o.description || "No description"}</div>
              </div>
              <div className="flex items-center gap-3">
                <span className={`text-xs font-medium ${o.is_active ? "text-emerald-700" : "text-slate-500"}`}>{o.is_active ? "Active" : "Inactive"}</span>
                {isPlatform && <Button variant="secondary" onClick={() => toggle(o)}>{o.is_active ? "Deactivate" : "Activate"}</Button>}
              </div>
            </li>
          ))}
        </ul>
      </Card>
    </div>
  );
}
