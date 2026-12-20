"use client";

import { useCallback, useState } from "react";
import {
  BarChart3,
  CalendarRange,
  Clapperboard,
  Cloud,
  Laptop,
  LogOut,
  RefreshCw,
  Sparkles,
} from "lucide-react";
import type { DashboardData, StagingItem } from "@/lib/types";
import { OverviewTab } from "@/components/OverviewTab";
import { CalendarTab } from "@/components/CalendarTab";
import { TheaterTab } from "@/components/TheaterTab";

type TabId = "overview" | "calendar" | "theater";

interface DashboardShellProps {
  initialData: DashboardData;
  initialStaging: StagingItem[];
  localMode: boolean;
  userEmail: string | null;
}

export function DashboardShell({
  initialData,
  initialStaging,
  localMode,
  userEmail,
}: DashboardShellProps) {
  const [tab, setTab] = useState<TabId>("overview");
  const [data, setData] = useState<DashboardData>(initialData);
  const [syncing, setSyncing] = useState(false);
  const [refreshing, setRefreshing] = useState(false);
  const [toast, setToast] = useState<string | null>(null);

  const showToast = useCallback((msg: string) => {
    setToast(msg);
    setTimeout(() => {
      setToast((prev) => (prev === msg ? null : prev));
    }, 3600);
  }, []);

  const refreshData = useCallback(async () => {
    setRefreshing(true);
    try {
      const res = await fetch("/api/dashboard", { cache: "no-store" });
      if (!res.ok) throw new Error("Failed to refresh");
      const fresh = (await res.json()) as DashboardData;
      setData(fresh);
      showToast("Reloaded latest studio data");
    } catch {
      showToast("Could not reload studio data");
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
      showToast(payload.message || "Triggered live GitHub Actions stats sync");
    } catch (err) {
      showToast(err instanceof Error ? err.message : "Could not trigger stats sync");
    } finally {
      setSyncing(false);
    }
  }, [showToast]);

  const pendingReviewCount = initialStaging.filter((i) => i.decision.status === "pending").length;

  const navItems: Array<{ id: TabId; label: string; icon: typeof BarChart3; badge?: number }> = [
    { id: "overview", label: "Overview", icon: BarChart3 },
    { id: "calendar", label: "Queue Calendar", icon: CalendarRange, badge: data.upcoming.length },
    {
      id: "theater",
      label: "Review Theater",
      icon: Clapperboard,
      badge: localMode && pendingReviewCount > 0 ? pendingReviewCount : undefined,
    },
  ];

  return (
    <div className="flex min-h-screen flex-col pb-20 md:pb-8">
      {/* Sticky Top Header */}
      <header className="sticky top-0 z-30 border-b border-slate-800/70 bg-[#090b10]/85 backdrop-blur-xl">
        <div className="mx-auto flex h-16 max-w-[1440px] items-center justify-between gap-4 px-4 sm:px-6 lg:px-8">
          {/* Brand */}
          <div className="flex items-center gap-3 min-w-0">
            <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br from-sky-400/20 via-indigo-400/20 to-violet-400/20 ring-1 ring-sky-400/30">
              <Sparkles className="h-4 w-4 text-sky-300" />
            </div>
            <div className="min-w-0">
              <div className="flex items-center gap-2">
                <h1 className="truncate text-sm font-semibold tracking-tight text-white sm:text-base">
                  Studio Command
                </h1>
                {localMode ? (
                  <span className="hidden items-center gap-1 rounded-full bg-emerald-500/12 px-2 py-0.5 text-[10px] font-semibold text-emerald-300 ring-1 ring-emerald-400/25 sm:inline-flex">
                    <Laptop className="h-2.5 w-2.5" />
                    Local Studio
                  </span>
                ) : (
                  <span className="hidden items-center gap-1 rounded-full bg-violet-500/12 px-2 py-0.5 text-[10px] font-semibold text-violet-300 ring-1 ring-violet-400/25 sm:inline-flex">
                    <Cloud className="h-2.5 w-2.5" />
                    Private Cloud
                  </span>
                )}
              </div>
              <p className="hidden truncate text-[11px] text-slate-400 sm:block">
                Synced {data.generated_at_pt} · {data.live_accounts_synced}/{data.summary.total_accounts} live profiles
              </p>
            </div>
          </div>

          {/* Desktop Center Segmented Navigation */}
          <nav className="hidden items-center gap-1 rounded-2xl border border-slate-800/80 bg-slate-900/70 p-1 md:flex">
            {navItems.map((item) => {
              const Icon = item.icon;
              const active = tab === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => setTab(item.id)}
                  className={`inline-flex items-center gap-2 rounded-xl px-4 py-1.5 text-xs font-medium transition ${
                    active
                      ? "bg-white text-slate-950 shadow-sm"
                      : "text-slate-300 hover:bg-slate-800/70 hover:text-white"
                  }`}
                >
                  <Icon className="h-3.5 w-3.5" />
                  <span>{item.label}</span>
                  {item.badge !== undefined && (
                    <span
                      className={`rounded-full px-1.5 py-0.2 font-mono text-[10px] ${
                        active ? "bg-slate-900/15 text-slate-800" : "bg-slate-800 text-slate-400"
                      }`}
                    >
                      {item.badge}
                    </span>
                  )}
                </button>
              );
            })}
          </nav>

          {/* Right Controls */}
          <div className="flex items-center gap-2">
            {localMode ? (
              <>
                <button
                  onClick={() => void refreshData()}
                  disabled={refreshing}
                  title="Reload stats JSON"
                  className="inline-flex h-9 w-9 items-center justify-center rounded-xl border border-slate-800 bg-slate-900/70 text-slate-300 transition hover:border-slate-600 hover:text-white disabled:opacity-50"
                >
                  <RefreshCw className={`h-4 w-4 ${refreshing ? "animate-spin" : ""}`} />
                </button>
                <button
                  onClick={() => void triggerSync()}
                  disabled={syncing}
                  className="inline-flex items-center gap-1.5 rounded-xl bg-sky-400/15 px-3.5 py-2 text-xs font-semibold text-sky-200 ring-1 ring-sky-400/35 transition hover:bg-sky-400/25 disabled:opacity-50"
                >
                  <RefreshCw className={`h-3.5 w-3.5 ${syncing ? "animate-spin" : ""}`} />
                  <span className="hidden sm:inline">{syncing ? "Syncing…" : "Sync Live Stats"}</span>
                  <span className="sm:hidden">Sync</span>
                </button>
              </>
            ) : (
              <div className="flex items-center gap-2">
                {userEmail && (
                  <span className="hidden max-w-[180px] truncate text-xs text-slate-400 lg:inline">{userEmail}</span>
                )}
                <a
                  href="/api/auth/signout"
                  className="inline-flex items-center gap-1.5 rounded-xl border border-slate-800 bg-slate-900/70 px-3 py-2 text-xs font-medium text-slate-300 transition hover:border-slate-600 hover:text-white"
                >
                  <LogOut className="h-3.5 w-3.5" />
                  <span>Sign out</span>
                </a>
              </div>
            )}
          </div>
        </div>
      </header>

      {/* Main Content Canvas */}
      <main className="mx-auto w-full max-w-[1440px] flex-1 px-4 py-7 sm:px-6 lg:px-8">
        {tab === "overview" && <OverviewTab data={data} />}
        {tab === "calendar" && <CalendarTab data={data} />}
        {tab === "theater" && (
          <TheaterTab initialItems={initialStaging} localMode={localMode} onToast={showToast} />
        )}
      </main>

      {/* Mobile Bottom Navigation */}
      <nav className="fixed inset-x-0 bottom-0 z-30 border-t border-slate-800/80 bg-[#090b10]/95 px-2 py-2 backdrop-blur-xl md:hidden">
        <div className="grid grid-cols-3 gap-1">
          {navItems.map((item) => {
            const Icon = item.icon;
            const active = tab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setTab(item.id)}
                className={`flex flex-col items-center justify-center gap-1 rounded-xl py-1.5 text-[11px] font-medium transition ${
                  active ? "bg-sky-400/15 text-sky-200" : "text-slate-400"
                }`}
              >
                <Icon className="h-4 w-4" />
                <span>{item.label}</span>
              </button>
            );
          })}
        </div>
      </nav>

      {/* Subtle Floating Toast */}
      {toast && (
        <div className="fixed bottom-20 right-4 z-50 rounded-xl border border-sky-400/30 bg-slate-900/95 px-4 py-2.5 text-xs font-medium text-sky-100 shadow-2xl backdrop-blur-lg md:bottom-6 md:right-6">
          {toast}
        </div>
      )}
    </div>
  );
}
