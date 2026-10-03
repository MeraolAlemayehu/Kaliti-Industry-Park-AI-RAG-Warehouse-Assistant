"use client";

import { useState, type FormEvent } from "react";
import { Alert, Button, Card, Field, Input, PageHeader } from "@/components/ui";
import { ApiError, api } from "@/lib/api";
import { useAuth } from "@/lib/auth";

export default function ProfilePage() {
  const { user, refresh } = useAuth();
  const [fullName, setFullName] = useState(user?.full_name ?? "");
  const [current, setCurrent] = useState("");
  const [next, setNext] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  async function save(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setNotice(null);
    try {
      const body: Record<string, string> = { full_name: fullName };
      if (next) { body.current_password = current; body.new_password = next; }
      await api("/auth/me", { method: "PATCH", body: JSON.stringify(body) });
      setCurrent(""); setNext("");
      await refresh();
      setNotice("Profile saved.");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not save profile.");
    }
  }

  return (
    <div className="max-w-xl space-y-6">
      <PageHeader title="Profile" description={user?.email} />
      {error && <Alert>{error}</Alert>}
      {notice && <Alert kind="success">{notice}</Alert>}
      <Card className="p-5">
        <form onSubmit={save} className="space-y-4">
          <Field label="Full name"><Input required minLength={2} value={fullName} onChange={(e) => setFullName(e.target.value)} /></Field>
          <h2 className="pt-2 font-semibold">Change password</h2>
          <Field label="Current password"><Input type="password" autoComplete="current-password" value={current} onChange={(e) => setCurrent(e.target.value)} /></Field>
          <Field label="New password" hint="Leave blank to keep your current password. At least 10 characters."><Input type="password" minLength={10} autoComplete="new-password" value={next} onChange={(e) => setNext(e.target.value)} /></Field>
          <Button type="submit">Save changes</Button>
        </form>
      </Card>
    </div>
  );
}
