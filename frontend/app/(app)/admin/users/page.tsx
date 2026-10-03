"use client";

import { useCallback, useEffect, useState, type FormEvent } from "react";
import { Alert, Button, Card, Field, Input, PageHeader, Select } from "@/components/ui";
import { ApiError, api, json } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import type { Invitation, User } from "@/types";

export default function UsersPage() {
  const { user: me } = useAuth();
  const [users, setUsers] = useState<User[]>([]);
  const [invites, setInvites] = useState<Invitation[]>([]);
  const [q, setQ] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [inviteEmail, setInviteEmail] = useState("");
  const [inviteRole, setInviteRole] = useState("member");

  const load = useCallback(async () => {
    try {
      const params = new URLSearchParams(q ? { q } : {});
      const [u, i] = await Promise.all([api<User[]>(`/admin/users?${params}`), api<Invitation[]>("/admin/invitations")]);
      setUsers(u);
      setInvites(i);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not load users.");
    }
  }, [q]);

  useEffect(() => { load(); }, [load]);

  async function patch(u: User, changes: Partial<User>) {
    setError(null);
    try {
      await api(`/admin/users/${u.id}`, { method: "PATCH", body: JSON.stringify(changes) });
      load();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Update failed.");
    }
  }

  async function invite(e: FormEvent) {
    e.preventDefault();
    setError(null);
    try {
      await api("/admin/invitations", json({ email: inviteEmail, role: inviteRole }));
      setNotice(`Invitation sent to ${inviteEmail}.`);
      setInviteEmail("");
      load();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not send invitation.");
    }
  }

  return (
    <div className="space-y-6">
      <PageHeader title="Users" description="Invite people, change roles, and deactivate accounts." />
      {error && <Alert>{error}</Alert>}
      {notice && <Alert kind="success">{notice}</Alert>}

      <Card className="p-5">
        <h2 className="mb-3 font-semibold">Invite a user</h2>
        <form onSubmit={invite} className="grid gap-3 md:grid-cols-[1fr_12rem_auto] md:items-end">
          <Field label="Email"><Input type="email" required value={inviteEmail} onChange={(e) => setInviteEmail(e.target.value)} /></Field>
          <Field label="Role">
            <Select value={inviteRole} onChange={(e) => setInviteRole(e.target.value)}>
              <option value="member">Member</option><option value="admin">Administrator</option>
            </Select>
          </Field>
          <Button type="submit">Send invitation</Button>
        </form>
        {invites.length > 0 && (
          <div className="mt-5 text-sm">
            <div className="mb-2 font-medium text-slate-600">Recent invitations</div>
            <ul className="divide-y divide-slate-100">
              {invites.slice(0, 10).map((i) => (
                <li key={i.id} className="flex justify-between py-2">
                  <span>{i.email} <span className="text-slate-400">· {i.role}</span></span>
                  <span className={i.accepted_at ? "text-emerald-700" : new Date(i.expires_at) < new Date() ? "text-red-700" : "text-amber-700"}>
                    {i.accepted_at ? "Accepted" : new Date(i.expires_at) < new Date() ? "Expired" : "Pending"}
                  </span>
                </li>
              ))}
            </ul>
          </div>
        )}
      </Card>

      <Card>
        <div className="border-b border-slate-200 p-4">
          <Input aria-label="Search users" placeholder="Search by name or email" value={q} onChange={(e) => setQ(e.target.value)} className="md:max-w-sm" />
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-500">
              <tr><th className="px-4 py-2.5">Name</th><th className="px-4 py-2.5">Email</th><th className="px-4 py-2.5">Organization</th><th className="px-4 py-2.5">Role</th><th className="px-4 py-2.5">Status</th></tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {users.map((u) => (
                <tr key={u.id}>
                  <td className="px-4 py-3">{u.full_name}</td>
                  <td className="px-4 py-3">{u.email}</td>
                  <td className="px-4 py-3">{u.organization_id ?? "Platform"}</td>
                  <td className="px-4 py-3">
                    <Select aria-label={`Role for ${u.email}`} value={u.role} disabled={u.id === me?.id}
                      onChange={(e) => patch(u, { role: e.target.value as User["role"] })} className="w-36 py-1">
                      <option value="member">Member</option><option value="admin">Administrator</option>
                    </Select>
                  </td>
                  <td className="px-4 py-3">
                    <Button variant="secondary" disabled={u.id === me?.id} onClick={() => patch(u, { is_active: !u.is_active })}>
                      {u.is_active ? "Deactivate" : "Activate"}
                    </Button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>
    </div>
  );
}
