"use client";

import { useMemo, useState } from "react";
import { Calendar, CheckCircle2, Clock, PauseCircle, AlertTriangle } from "lucide-react";
import type { AccountData, DashboardData, UpcomingItem } from "@/lib/types";

function fmtDayHeader(dateStr: string): { title: string; sub: string } {
  const [y, m, d] = dateStr.split("-").map(Number);
  const dt = new Date(y, m - 1, d);
  const weekday = dt.toLocaleDateString("en-US", { weekday: "long" });
  const nice = dt.toLocaleDateString("en-US", { month: "short", day: "numeric" });
  return { title: `${weekday}, ${nice}`, sub: dateStr };
}

function fmtTime12(hhmm: string): string {
  const [h, m] = hhmm.split(":").map(Number);
  const ampm = h >= 12 ? "PM" : "AM";
  const h12 = h % 12 || 12;
  return `${h12}:${String(m).padStart(2, "0")} ${ampm}`;
}

function fmtLastDate(iso: string | null): string {
  if (!iso) return "Empty";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return "—";
  return d.toLocaleDateString("en-US", { month: "short", day: "numeric" });
}

export function CalendarTab({ data }: { data: DashboardData }) {
  const [accountFilter, setAccountFilter] = useState<string>("all");

  const accountMap = useMemo(() => {
    const map = new Map<string, AccountData>();
    for (const a of data.accounts) map.set(a.id, a);
    return map;
  }, [data.accounts]);

  const runwaySorted = useMemo(() => {
    return [...data.accounts].sort((a, b) => {
      if (a.enabled !== b.enabled) return a.enabled ? -1 : 1;
      return a.runway_days - b.runway_days;
    });
  }, [data.accounts]);

  const groupedByDay = useMemo(() => {
    const filtered = accountFilter === "all"
      ? data.upcoming
      : data.upcoming.filter((u) => u.account_id === accountFilter);

    const map = new Map<string, UpcomingItem[]>();
    for (const item of filtered) {
      const list = map.get(item.date_pt) || [];
      list.push(item);
      map.set(item.date_pt, list);
    }
    return Array.from(map.entries()).sort((a, b) => a[0].localeCompare(b[0]));
  }, [data.upcoming, accountFilter]);

  return (
    <div className="space-y-8">
      {/* Runway Health Grid */}
      <section className="space-y-4">
        <div className="flex flex-wrap items-end justify-between gap-2">
          <div>
            <h2 className="text-base font-semibold text-white">Queue Runway Health</h2>
            <p className="text-xs text-slate-400">
              Sorted by earliest run-out date so you always see what needs fresh Reels first
            </p>
          </div>
          <div className="font-mono text-xs text-slate-400">
            <span className="text-white">{data.upcoming.length}</span> total Reels queued across{" "}
            <span className="text-white">{data.summary.active_accounts}</span> active accounts
          </div>
        </div>

        <div className="grid grid-cols-1 gap-3.5 sm:grid-cols-2 lg:grid-cols-5">
          {runwaySorted.map((a) => {
            const pct = Math.min(100, (a.runway_days / 10) * 100);
            const selected = accountFilter === a.id;
            const icon = !a.enabled ? (
              <PauseCircle className="h-4 w-4 text-slate-500" />
            ) : a.health === "healthy" ? (
              <CheckCircle2 className="h-4 w-4 text-emerald-400" />
            ) : (
              <AlertTriangle className="h-4 w-4 text-amber-400" />
            );

            return (
              <button
                key={a.id}
                onClick={() => setAccountFilter(selected ? "all" : a.id)}
                className={`studio-card studio-card-hover rounded-2xl p-4 text-left ${
                  selected ? "ring-2 ring-sky-400/70" : ""
                } ${!a.enabled ? "opacity-55" : ""}`}
              >
                <div className="flex items-center justify-between gap-2">
                  <div className="flex items-center gap-2 min-w-0">
                    <span className="h-2.5 w-2.5 shrink-0 rounded-full" style={{ backgroundColor: a.accent }} />
                    <span className="truncate text-sm font-semibold text-white">{a.handle}</span>
                  </div>
                  {icon}
                </div>

                <div className="mt-3 flex items-baseline justify-between">
                  <span className="font-mono text-xl font-semibold text-white tabular-nums">
                    {a.enabled ? `${a.runway_days.toFixed(1)}d` : "Off"}
                  </span>
                  <span className="text-xs text-slate-400">
                    {a.ready_count} ready · til <span className="text-slate-200">{fmtLastDate(a.last_slot)}</span>
                  </span>
                </div>

                <div className="mt-2.5 h-1.5 w-full overflow-hidden rounded-full bg-slate-800">
                  <div
                    className="h-full rounded-full"
                    style={{
                      width: `${a.enabled ? Math.max(8, pct) : 0}%`,
                      backgroundColor: a.accent,
                    }}
                  />
                </div>

                <div className="mt-2.5 flex items-center gap-1.5 text-[11px] text-slate-400">
                  <Clock className="h-3 w-3 text-slate-500" />
                  <span>{a.post_times.map(fmtTime12).join(" · ")} PT</span>
                </div>
              </button>
            );
          })}
        </div>
      </section>

      {/* Filter Pills */}
      <section className="space-y-4">
        <div className="flex flex-wrap items-center gap-2">
          <button
            onClick={() => setAccountFilter("all")}
            className={`rounded-xl px-3.5 py-2 text-xs font-medium transition ${
              accountFilter === "all"
                ? "bg-white text-slate-950"
                : "border border-slate-800 bg-slate-900/70 text-slate-300 hover:border-slate-600"
            }`}
          >
            All Upcoming ({data.upcoming.length})
          </button>
          {data.accounts
            .filter((a) => a.ready_count > 0)
            .map((a) => {
              const active = accountFilter === a.id;
              return (
                <button
                  key={a.id}
                  onClick={() => setAccountFilter(active ? "all" : a.id)}
                  className={`inline-flex items-center gap-2 rounded-xl px-3 py-2 text-xs font-medium transition ${
                    active
                      ? "bg-slate-800 text-white ring-1 ring-sky-400/60"
                      : "border border-slate-800/90 bg-slate-900/50 text-slate-300 hover:border-slate-700"
                  }`}
                >
                  <span className="h-2 w-2 rounded-full" style={{ backgroundColor: a.accent }} />
                  <span>{a.handle}</span>
                  <span className="font-mono text-[11px] text-slate-400">{a.ready_count}</span>
                </button>
              );
            })}
        </div>

        {/* Day-by-Day Clean Schedule */}
        <div className="space-y-5">
          {groupedByDay.map(([day, items]) => {
            const { title } = fmtDayHeader(day);
            return (
              <div key={day} className="studio-card overflow-hidden rounded-2xl">
                <div className="flex items-center justify-between border-b border-slate-800/80 bg-slate-900/40 px-6 py-3.5">
                  <div className="flex items-center gap-2.5">
                    <Calendar className="h-4 w-4 text-sky-300" />
                    <h3 className="text-sm font-semibold text-white">{title}</h3>
                  </div>
                  <span className="rounded-full bg-slate-800/90 px-2.5 py-0.5 font-mono text-xs text-slate-300">
                    {items.length} {items.length === 1 ? "post" : "posts"}
                  </span>
                </div>

                <div className="divide-y divide-slate-800/50">
                  {items.map((item) => {
                    const acct = accountMap.get(item.account_id);
                    const accent = acct?.accent || "#38BDF8";
                    const firstLine = (item.caption || item.folder).split("\n")[0];
                    return (
                      <div
                        key={`${item.account_id}:${item.folder}:${item.scheduled_at}`}
                        className="flex flex-col gap-2 px-6 py-3.5 transition hover:bg-slate-800/30 sm:flex-row sm:items-center sm:justify-between"
                      >
                        <div className="flex items-center gap-4 min-w-0">
                          <span className="w-20 shrink-0 font-mono text-xs font-medium text-slate-400 tabular-nums">
                            {fmtTime12(item.time_pt)}
                          </span>
                          <span
                            className="h-7 w-1 shrink-0 rounded-full"
                            style={{ backgroundColor: accent }}
                          />
                          <div className="min-w-0">
                            <div className="flex flex-wrap items-center gap-2">
                              <span className="text-xs font-semibold" style={{ color: accent }}>
                                {acct?.handle || item.account_id}
                              </span>
                              <span className="font-mono text-[11px] text-slate-500">#{item.folder}</span>
                              <span className="rounded bg-slate-800/90 px-1.5 py-0.5 text-[10px] text-slate-300">
                                {item.format}
                              </span>
                            </div>
                            <p className="mt-0.5 truncate text-sm text-slate-200">{firstLine}</p>
                          </div>
                        </div>

                        <div className="flex shrink-0 items-center gap-2 pl-24 sm:pl-0">
                          <span className="rounded-full bg-emerald-500/12 px-2.5 py-1 text-[11px] font-medium text-emerald-300 ring-1 ring-emerald-500/25">
                            IG Ready
                          </span>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            );
          })}
        </div>
      </section>
    </div>
  );
}
