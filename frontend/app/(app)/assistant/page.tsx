"use client";

import { Suspense, useCallback, useEffect, useRef, useState } from "react";
import { useSearchParams } from "next/navigation";
import Link from "next/link";
import { Copy, MessageSquarePlus, Pencil, RotateCcw, Trash2, Check } from "lucide-react";
import { Alert, Button, Card, EmptyState, Input } from "@/components/ui";
import { ApiError, api, json } from "@/lib/api";
import type { ChatResponse, Citation, Conversation, StoredMessage } from "@/types";

interface Msg {
  id: string;
  role: "user" | "assistant";
  content: string;
  citations?: Citation[];
  insufficient?: boolean;
}

const SUGGESTIONS = [
  "What are the receiving procedures?",
  "What are the safety requirements?",
  "Summarize the dispatch procedure.",
  "Which document explains inventory management?",
];

function Assistant() {
  const params = useSearchParams();
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeId, setActiveId] = useState<number | null>(null);
  const [messages, setMessages] = useState<Msg[]>([]);
  const [input, setInput] = useState("");
  const [pending, setPending] = useState(false);
  const [failedQuestion, setFailedQuestion] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [copied, setCopied] = useState<string | null>(null);
  const [renamingId, setRenamingId] = useState<number | null>(null);
  const [renameValue, setRenameValue] = useState("");
  const bottom = useRef<HTMLDivElement>(null);

  const loadConversations = useCallback(() => {
    api<Conversation[]>("/chat/conversations").then(setConversations).catch(() => setError("Could not load conversations."));
  }, []);

  const openConversation = useCallback(async (id: number) => {
    const conv = await api<{ id: number; messages: StoredMessage[] }>(`/chat/conversations/${id}`);
    setActiveId(id);
    setMessages(conv.messages.map((m) => ({ id: String(m.id), role: m.role, content: m.content, citations: m.citations ?? undefined })));
  }, []);

  useEffect(() => { loadConversations(); }, [loadConversations]);
  useEffect(() => {
    const c = params.get("c");
    if (c) openConversation(Number(c)).catch(() => setError("Conversation not found."));
  }, [params, openConversation]);
  useEffect(() => { bottom.current?.scrollIntoView({ behavior: "smooth" }); }, [messages, pending]);

  function newConversation() {
    setActiveId(null);
    setMessages([]);
    setFailedQuestion(null);
    setError(null);
  }

  async function send(question: string) {
    const q = question.trim();
    if (!q || pending) return;
    setPending(true);
    setError(null);
    setFailedQuestion(null);
    setInput("");
    setMessages((m) => [...m, { id: crypto.randomUUID(), role: "user", content: q }]);
    try {
      const res = await api<ChatResponse>("/chat", json({ question: q, conversation_id: activeId }));
      setActiveId(res.conversation_id);
      setMessages((m) => [...m, {
        id: crypto.randomUUID(), role: "assistant", content: res.answer,
        citations: res.citations, insufficient: res.insufficient,
      }]);
      loadConversations();
    } catch (err) {
      setMessages((m) => m.slice(0, -1));
      setInput(q);
      setFailedQuestion(q);
      setError(err instanceof ApiError ? err.message : "Could not reach the assistant.");
    } finally {
      setPending(false);
    }
  }

  async function copy(id: string, text: string) {
    await navigator.clipboard.writeText(text);
    setCopied(id);
    setTimeout(() => setCopied(null), 1500);
  }

  async function renameConversation(id: number) {
    const title = renameValue.trim();
    if (!title) return setRenamingId(null);
    await api(`/chat/conversations/${id}`, { method: "PATCH", body: JSON.stringify({ title }) });
    setRenamingId(null);
    loadConversations();
  }

  async function deleteConversation(id: number) {
    if (!window.confirm("Delete this conversation? This cannot be undone.")) return;
    await api(`/chat/conversations/${id}`, { method: "DELETE" });
    if (activeId === id) newConversation();
    loadConversations();
  }

  return (
    <div className="grid gap-6 lg:h-[calc(100vh-8rem)] lg:grid-cols-[18rem_1fr]">
      <Card className="flex flex-col overflow-hidden">
        <div className="border-b border-slate-200 p-3">
          <Button onClick={newConversation} variant="secondary" className="w-full"><MessageSquarePlus className="h-4 w-4" /> New conversation</Button>
        </div>
        <ul className="flex-1 space-y-0.5 overflow-y-auto p-2">
          {conversations.length === 0 && <li className="p-3 text-sm text-slate-500">No conversations yet.</li>}
          {conversations.map((c) => (
            <li key={c.id} className={`group rounded-md px-2 py-2 text-sm ${activeId === c.id ? "bg-brand-50" : "hover:bg-slate-50"}`}>
              {renamingId === c.id ? (
                <Input autoFocus value={renameValue} onChange={(e) => setRenameValue(e.target.value)}
                  onBlur={() => renameConversation(c.id)}
                  onKeyDown={(e) => { if (e.key === "Enter") renameConversation(c.id); if (e.key === "Escape") setRenamingId(null); }} />
              ) : (
                <div className="flex items-center justify-between gap-2">
                  <button className="min-w-0 flex-1 truncate text-left" onClick={() => openConversation(c.id)}>{c.title}</button>
                  <span className="flex shrink-0 gap-1 opacity-0 transition group-hover:opacity-100 focus-within:opacity-100">
                    <button aria-label="Rename conversation" className="rounded p-1 hover:bg-white" onClick={() => { setRenamingId(c.id); setRenameValue(c.title); }}><Pencil className="h-3.5 w-3.5" /></button>
                    <button aria-label="Delete conversation" className="rounded p-1 hover:bg-white" onClick={() => deleteConversation(c.id)}><Trash2 className="h-3.5 w-3.5" /></button>
                  </span>
                </div>
              )}
            </li>
          ))}
        </ul>
      </Card>

      <Card className="flex min-h-[60vh] flex-col overflow-hidden">
        <div className="flex-1 space-y-5 overflow-y-auto p-5">
          {messages.length === 0 && (
            <div className="space-y-4">
              <EmptyState>Ask a question about your organization&apos;s documents and the shared park documents. Answers cite their sources.</EmptyState>
              <div className="flex flex-wrap gap-2">
                {SUGGESTIONS.map((s) => (
                  <button key={s} onClick={() => send(s)} className="rounded-full border border-slate-300 px-3 py-1.5 text-sm hover:bg-slate-50">{s}</button>
                ))}
              </div>
            </div>
          )}
          {messages.map((m) => (
            <div key={m.id} className={m.role === "user" ? "flex justify-end" : ""}>
              {m.role === "user" ? (
                <div className="max-w-[80%] rounded-2xl rounded-br-sm bg-brand-600 px-4 py-2.5 text-sm text-white">{m.content}</div>
              ) : (
                <div className="max-w-[90%] space-y-3">
                  <div className={`whitespace-pre-wrap rounded-2xl rounded-bl-sm px-4 py-3 text-sm leading-relaxed ${m.insufficient ? "bg-amber-50 text-amber-900" : "bg-slate-100 text-slate-900"}`}>{m.content}</div>
                  {m.citations && m.citations.length > 0 && (
                    <div className="space-y-1.5 text-xs">
                      <div className="font-medium text-slate-500">Sources</div>
                      {m.citations.map((c) => (
                        <details key={c.chunk_id} className="rounded-md border border-slate-200 bg-white px-3 py-2">
                          <summary className="cursor-pointer">
                            <span className="font-semibold">[{c.label}]</span>{" "}
                            <Link href={`/documents/${c.document_id}`} className="text-brand-600 hover:underline">{c.title}</Link>
                            <span className="ml-2 text-slate-400">relevance {c.score.toFixed(2)}</span>
                          </summary>
                          <p className="mt-2 text-slate-600">{c.excerpt}</p>
                        </details>
                      ))}
                    </div>
                  )}
                  <button onClick={() => copy(m.id, m.content)} className="inline-flex items-center gap-1 text-xs text-slate-500 hover:text-slate-800">
                    {copied === m.id ? <Check className="h-3.5 w-3.5" /> : <Copy className="h-3.5 w-3.5" />}
                    {copied === m.id ? "Copied" : "Copy answer"}
                  </button>
                </div>
              )}
            </div>
          ))}
          {pending && <div className="text-sm text-slate-500" role="status">Searching documents and composing an answer…</div>}
          <div ref={bottom} />
        </div>
        <div className="border-t border-slate-200 p-4">
          {error && (
            <div className="mb-3 flex items-center justify-between gap-3">
              <Alert>{error}</Alert>
              {failedQuestion && <Button variant="secondary" onClick={() => send(failedQuestion)}><RotateCcw className="h-4 w-4" /> Retry</Button>}
            </div>
          )}
          <form onSubmit={(e) => { e.preventDefault(); send(input); }} className="flex gap-2">
            <Input aria-label="Your question" placeholder="Ask about your documents…" maxLength={2000} value={input} onChange={(e) => setInput(e.target.value)} disabled={pending} />
            <Button type="submit" disabled={pending || !input.trim()}>Send</Button>
          </form>
        </div>
      </Card>
    </div>
  );
}

export default function AssistantPage() {
  return <Suspense fallback={null}><Assistant /></Suspense>;
}
