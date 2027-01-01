"use client";

import { useCallback, useEffect, useState } from "react";
import { Moon, RefreshCw, Sun } from "lucide-react";
import type { DashboardData, StagingItem } from "@/lib/types";
import { OverviewTab } from "@/components/OverviewTab";
import { CalendarTab } from "@/components/CalendarTab";
import { TheaterTab } from "@/components/TheaterTab";
import { AssetsTab } from "@/components/AssetsTab";

type TabId = "overview" | "schedule" | "review" | "assets";

interface DashboardShellProps {
  initialData: DashboardData;
  initialStaging: StagingItem[];
}

export function DashboardShell({ initialData, initialStaging }: DashboardShellProps) {
  const [tab, setTab] = useState<TabId>("overview");
  const [data, setData] = useState<DashboardData>(initialData);
  const [staging, setStaging] = useState<StagingItem[]>(initialStaging);
  const [syncing, setSyncing] = useState(false);
  const [refreshing, setRefreshing] = useState(false);
  const [dark, setDark] = useState(false);
  const [toast, setToast] = useState<string | null>(null);

  useEffect(() => {
    setDark(document.documentElement.classList.contains("dark"));
    const q = new URLSearchParams(window.location.search).get("tab");
    if (q === "overview" || q === "schedule" || q === "review" || q === "assets") {
      setTab(q);
    }
  }, []);

  const toggleTheme = () => {
    const next = !dark;
    setDark(next);
    document.documentElement.classList.toggle("dark", next);
    try {
      localStorage.setItem("studio-theme", next ? "dark" : "light");
    } catch {
      // ignore storage errors
    }
  };

  const showToast = useCallback((msg: string) => {
    setToast(msg);
    setTimeout(() => {
      setToast((prev) => (prev === msg ? null : prev));
    }, 3400);
  }, []);

  const refreshData = useCallback(async () => {
    setRefreshing(true);
    try {
      const [dRes, sRes] = await Promise.all([
        fetch("/api/dashboard?fetch=1", { cache: "no-store" }),
        fetch("/api/staging", { cache: "no-store" }),
      ]);
      if (dRes.ok) setData((await dRes.json()) as DashboardData);
      if (sRes.ok) {
        const sPayload = (await sRes.json()) as { items?: StagingItem[] };
        if (Array.isArray(sPayload.items)) setStaging(sPayload.items);
      }
      showToast("Pulled latest stats");
    } catch {
      showToast("Could not reload stats");
    } finally {
      setRefreshing(false);
    }
  }, [showToast]);

  const triggerSync = useCallback(async () => {
    setSyncing(true);
    try {
      const res = await fetch("/api/sync", { method: "POST" });
      const payload = (await res.json()) as { ok?: boolean; message?: string; error?: string };
      if (!res.ok || !payload.ok) {
        throw new Error(payload.error || "Sync failed");
      }
      showToast("Sync started on GitHub (~1m50s, free on public repo) — click reload when done");
    } catch (err) {
      showToast(err instanceof Error ? err.message : "Could not trigger sync");
    } finally {
      setSyncing(false);
    }
  }, [showToast]);

  const pendingCount = staging.filter((i) => i.decision.status === "pending").length;

  const tabs: Array<{ id: TabId; label: string; count?: number }> = [
    { id: "overview", label: "Overview" },
    { id: "schedule", label: "Schedule", count: data.upcoming.length },
    { id: "review", label: "Review", count: pendingCount > 0 ? pendingCount : undefined },
    { id: "assets", label: "Brand Kit" },
  ];

  return (
    <div className="min-h-screen pb-16">
      {/* Minimal Editorial Header */}
      <header
        className="sticky top-0 z-30 border-b border-[var(--border)] backdrop-blur-md"
        style={{ backgroundColor: "var(--header-bg)" }}
      >
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-x-4 gap-y-2 px-4 py-2.5 sm:h-14 sm:flex-nowrap sm:px-8 sm:py-0">
          <div className="flex items-baseline gap-3 min-w-0">
            <span className="text-[15px] font-semibold tracking-tight text-[var(--ink)]">Studio</span>
            <span className="hidden text-xs text-[var(--ink-muted)] sm:inline">
              Synced {data.generated_at_pt}
            </span>
          </div>

          <nav className="order-3 flex w-full items-center gap-1 overflow-x-auto rounded-lg bg-[var(--track)] p-1 sm:order-none sm:w-auto">
            {tabs.map((item) => {
              const active = tab === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => setTab(item.id)}
                  className={`inline-flex shrink-0 items-center gap-1 whitespace-nowrap rounded-md px-2.5 py-1.5 text-xs font-medium transition sm:gap-1.5 sm:px-3.5 ${
                    active
                      ? "bg-[var(--surface)] text-[var(--ink)] shadow-xs"
                      : "text-[var(--ink-secondary)] hover:text-[var(--ink)]"
                  }`}
                >
                  <span>{item.label}</span>
                  {item.count !== undefined && (
                    <span className="font-mono text-[11px] text-[var(--ink-muted)] tabular-nums">
                      {item.count}
                    </span>
                  )}
                </button>
              );
            })}
          </nav>

          <div className="flex items-center gap-2">
            <button
              onClick={toggleTheme}
              title={dark ? "Switch to light mode" : "Switch to dark mode"}
              className="inline-flex h-8 w-8 items-center justify-center rounded-lg border border-[var(--border)] bg-[var(--surface)] text-[var(--ink-secondary)] transition hover:border-[var(--border-strong)] hover:text-[var(--ink)]"
            >
              {dark ? <Sun className="h-3.5 w-3.5" /> : <Moon className="h-3.5 w-3.5" />}
            </button>
            <button
              onClick={() => void refreshData()}
              disabled={refreshing}
              title="Pull latest stats from GitHub"
              className="inline-flex h-8 w-8 items-center justify-center rounded-lg border border-[var(--border)] bg-[var(--surface)] text-[var(--ink-secondary)] transition hover:border-[var(--border-strong)] hover:text-[var(--ink)] disabled:opacity-50"
            >
              <RefreshCw className={`h-3.5 w-3.5 ${refreshing ? "animate-spin" : ""}`} />
            </button>
            <button
              onClick={() => void triggerSync()}
              disabled={syncing}
              className="inline-flex h-8 items-center gap-1.5 rounded-lg bg-[var(--btn-bg)] px-3 text-xs font-medium text-[var(--btn-fg)] transition hover:bg-[var(--btn-hover)] disabled:opacity-50"
            >
              <span>{syncing ? "Syncing…" : "Sync"}</span>
            </button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="mx-auto max-w-6xl px-5 py-8 sm:px-8">
        {tab === "overview" && <OverviewTab data={data} />}
        {tab === "schedule" && <CalendarTab data={data} />}
        {tab === "review" && (
          <TheaterTab items={staging} onItemsChange={setStaging} onToast={showToast} />
        )}
        {tab === "assets" && <AssetsTab />}
      </main>

      {/* Quiet Toast */}
      {toast && (
        <div className="fixed bottom-5 right-5 z-50 rounded-lg border border-[var(--border)] bg-[var(--btn-bg)] px-3.5 py-2 text-xs font-medium text-[var(--btn-fg)] shadow-lg">
          {toast}
        </div>
      )}
    </div>
  );
}
