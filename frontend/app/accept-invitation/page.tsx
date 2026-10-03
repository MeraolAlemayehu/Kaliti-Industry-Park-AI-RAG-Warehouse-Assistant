"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { Suspense, useState, type FormEvent } from "react";
import { Alert, Button, Field, Input } from "@/components/ui";
import { ApiError, api, json } from "@/lib/api";

function AcceptForm() {
  const token = useSearchParams().get("token") ?? "";
  const [fullName, setFullName] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [done, setDone] = useState(false);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    try {
      await api("/auth/invitations/accept", json({ token, full_name: fullName, password }));
      setDone(true);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not accept invitation.");
    }
  }

  if (!token) return <Alert>This invitation link is incomplete.</Alert>;
  if (done) return (
    <div className="space-y-4">
      <Alert kind="success">Your account is ready.</Alert>
      <Link href="/login" className="text-brand-600 hover:underline">Sign in</Link>
    </div>
  );
  return (
    <form onSubmit={onSubmit} className="space-y-4">
      {error && <Alert>{error}</Alert>}
      <Field label="Full name"><Input required minLength={2} value={fullName} onChange={(e) => setFullName(e.target.value)} /></Field>
      <Field label="Password" hint="At least 10 characters."><Input type="password" required minLength={10} value={password} onChange={(e) => setPassword(e.target.value)} /></Field>
      <Button type="submit" className="w-full">Create account</Button>
    </form>
  );
}

export default function AcceptInvitationPage() {
  return (
    <main className="flex min-h-screen items-center justify-center p-6">
      <div className="w-full max-w-sm space-y-4 rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <h1 className="text-xl font-semibold">Accept your invitation</h1>
        <Suspense fallback={null}><AcceptForm /></Suspense>
      </div>
    </main>
  );
}
