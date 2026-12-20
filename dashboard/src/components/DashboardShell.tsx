"use client";

import { useCallback, useState } from "react";
import { RefreshCw } from "lucide-react";
import type { DashboardData, StagingItem } from "@/lib/types";
import { OverviewTab } from "@/components/OverviewTab";
import { CalendarTab } from "@/components/CalendarTab";
import { TheaterTab } from "@/components/TheaterTab";

type TabId = "overview" | "schedule" | "review";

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
  const [toast, setToast] = useState<string | null>(null);

  const showToast = useCallback((msg: string) => {
    setToast(msg);
    setTimeout(() => {
      setToast((prev) => (prev === msg ? null : prev));
    }, 3200);
  }, []);

  const refreshData = useCallback(async () => {
    setRefreshing(true);
    try {
      const [dRes, sRes] = await Promise.all([
        fetch("/api/dashboard", { cache: "no-store" }),
        fetch("/api/staging", { cache: "no-store" }),
      ]);
      if (dRes.ok) setData((await dRes.json()) as DashboardData);
      if (sRes.ok) {
        const sPayload = (await sRes.json()) as { items?: StagingItem[] };
        if (Array.isArray(sPayload.items)) setStaging(sPayload.items);
      }
      showToast("Reloaded latest local stats");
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
      showToast("Live Instagram sync started in GitHub Actions (~90s)");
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
  ];

  return (
    <div className="min-h-screen pb-16">
      {/* Minimal Editorial Header */}
      <header className="sticky top-0 z-30 border-b border-[#E6E4DC] bg-[#F7F6F2]/92 backdrop-blur-md">
        <div className="mx-auto flex h-14 max-w-6xl items-center justify-between gap-4 px-5 sm:px-8">
          <div className="flex items-baseline gap-3 min-w-0">
            <span className="text-[15px] font-semibold tracking-tight text-zinc-950">Studio</span>
            <span className="hidden text-xs text-zinc-500 sm:inline">
              Synced {data.generated_at_pt}
            </span>
          </div>

          <nav className="flex items-center gap-1 rounded-lg bg-[#ECEAE2] p-1">
            {tabs.map((item) => {
              const active = tab === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => setTab(item.id)}
                  className={`inline-flex items-center gap-1.5 rounded-md px-3.5 py-1.5 text-xs font-medium transition ${
                    active
                      ? "bg-white text-zinc-950 shadow-xs"
                      : "text-zinc-600 hover:text-zinc-950"
                  }`}
                >
                  <span>{item.label}</span>
                  {item.count !== undefined && (
                    <span
                      className={`font-mono text-[11px] tabular-nums ${
                        active ? "text-zinc-500" : "text-zinc-400"
                      }`}
                    >
                      {item.count}
                    </span>
                  )}
                </button>
              );
            })}
          </nav>

          <div className="flex items-center gap-2">
            <button
              onClick={() => void refreshData()}
              disabled={refreshing}
              title="Reload stats"
              className="inline-flex h-8 w-8 items-center justify-center rounded-lg border border-[#E2DFD7] bg-white text-zinc-600 transition hover:border-zinc-400 hover:text-zinc-950 disabled:opacity-50"
            >
              <RefreshCw className={`h-3.5 w-3.5 ${refreshing ? "animate-spin" : ""}`} />
            </button>
            <button
              onClick={() => void triggerSync()}
              disabled={syncing}
              className="inline-flex h-8 items-center gap-1.5 rounded-lg bg-zinc-900 px-3 text-xs font-medium text-white transition hover:bg-zinc-800 disabled:opacity-50"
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
      </main>

      {/* Quiet Toast */}
      {toast && (
        <div className="fixed bottom-5 right-5 z-50 rounded-lg border border-zinc-800 bg-zinc-900 px-3.5 py-2 text-xs font-medium text-white shadow-lg">
          {toast}
        </div>
      )}
    </div>
  );
}
