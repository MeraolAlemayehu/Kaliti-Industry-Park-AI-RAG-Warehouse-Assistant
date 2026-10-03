"use client";

import Link from "next/link";
import { useState, type FormEvent } from "react";
import { Alert, Button, Field, Input } from "@/components/ui";
import { api, json } from "@/lib/api";

export default function ForgotPasswordPage() {
  const [email, setEmail] = useState("");
  const [message, setMessage] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setBusy(true);
    try {
      const res = await api<{ message: string }>("/auth/password-reset/request", json({ email }));
      setMessage(res.message);
    } catch {
      setMessage("If an account exists for that email, a reset link has been sent.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="flex min-h-screen items-center justify-center p-6">
      <form onSubmit={onSubmit} className="w-full max-w-sm space-y-4 rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <h1 className="text-xl font-semibold">Reset your password</h1>
        {message ? <Alert kind="success">{message}</Alert> : (
          <Field label="Email">
            <Input type="email" required value={email} onChange={(e) => setEmail(e.target.value)} />
          </Field>
        )}
        {!message && <Button type="submit" disabled={busy} className="w-full">Send reset link</Button>}
        <Link href="/login" className="block text-center text-sm text-brand-600 hover:underline">Back to sign in</Link>
      </form>
    </main>
  );
}
