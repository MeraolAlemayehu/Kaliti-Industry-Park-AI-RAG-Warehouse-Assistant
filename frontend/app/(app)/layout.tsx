"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, type ReactNode } from "react";
import { BarChart3, FileText, LogOut, MessageSquare, ScrollText, Settings, Building2, Users, UserCircle } from "lucide-react";
import { useAuth } from "@/lib/auth";

const nav = [
  { href: "/dashboard", label: "Dashboard", icon: BarChart3 },
  { href: "/assistant", label: "AI Assistant", icon: MessageSquare },
  { href: "/documents", label: "Documents", icon: FileText },
];
const adminNav = [
  { href: "/admin/users", label: "Users", icon: Users },
  { href: "/admin/organizations", label: "Organizations", icon: Building2 },
  { href: "/admin/audit", label: "Audit log", icon: ScrollText },
];

export default function AppLayout({ children }: { children: ReactNode }) {
  const { user, loading, logout } = useAuth();
  const router = useRouter();
  const pathname = usePathname();

  useEffect(() => {
    if (!loading && !user) router.replace("/login");
  }, [loading, user, router]);

  if (loading || !user) {
    return <div className="flex min-h-screen items-center justify-center text-sm text-slate-500">Loading…</div>;
  }

  const isAdmin = user.role === "admin";
  const link = (item: (typeof nav)[number]) => {
    const active = pathname === item.href || pathname.startsWith(item.href + "/");
    const Icon = item.icon;
    return (
      <Link key={item.href} href={item.href}
        className={`flex items-center gap-3 rounded-md px-3 py-2 text-sm ${active ? "bg-brand-50 font-medium text-brand-700" : "text-slate-700 hover:bg-slate-100"}`}>
        <Icon className="h-4 w-4" aria-hidden /> {item.label}
      </Link>
    );
  };

  return (
    <div className="flex min-h-screen">
      <aside className="hidden w-60 shrink-0 flex-col border-r border-slate-200 bg-white p-4 md:flex">
        <div className="mb-6 px-2 text-sm font-semibold">Kaliti Assistant</div>
        <nav className="space-y-1">{nav.map(link)}</nav>
        {isAdmin && (
          <>
            <div className="mt-6 px-3 pb-1 text-xs font-semibold uppercase tracking-wide text-slate-400">Administration</div>
            <nav className="space-y-1">{adminNav.map(link)}</nav>
          </>
        )}
        <div className="mt-auto space-y-1 border-t border-slate-200 pt-4">
          <Link href="/profile" className="flex items-center gap-3 rounded-md px-3 py-2 text-sm text-slate-700 hover:bg-slate-100">
            <UserCircle className="h-4 w-4" aria-hidden /> {user.full_name}
          </Link>
          <button onClick={() => { logout(); router.replace("/login"); }}
            className="flex w-full items-center gap-3 rounded-md px-3 py-2 text-left text-sm text-slate-700 hover:bg-slate-100">
            <LogOut className="h-4 w-4" aria-hidden /> Sign out
          </button>
        </div>
      </aside>
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="flex items-center justify-between border-b border-slate-200 bg-white px-4 py-3 md:hidden">
          <span className="text-sm font-semibold">Kaliti Assistant</span>
          <div className="flex gap-3 text-sm">
            {nav.map((n) => <Link key={n.href} href={n.href} className="text-brand-700">{n.label.split(" ")[0]}</Link>)}
            {isAdmin && <Link href="/admin/users" className="text-brand-700"><Settings className="h-4 w-4" aria-label="Admin" /></Link>}
          </div>
        </header>
        <main className="flex-1 p-4 md:p-8">{children}</main>
      </div>
    </div>
  );
}
