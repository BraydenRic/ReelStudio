"use client";

import { useMemo, useState } from "react";
import type { AccountData, DashboardData, UpcomingItem } from "@/lib/types";

function fmtDayHeader(dateStr: string): string {
  const [y, m, d] = dateStr.split("-").map(Number);
  const dt = new Date(y, m - 1, d);
  return dt.toLocaleDateString("en-US", { weekday: "long", month: "short", day: "numeric" });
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

function cleanText(raw: string): string {
  return raw
    .replace(/[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}\u{FE0F}]/gu, "")
    .replace(/\s+/g, " ")
    .trim();
}

export function CalendarTab({ data }: { data: DashboardData }) {
  const [accountFilter, setAccountFilter] = useState<string>("all");

  const accountMap = useMemo(() => {
    const map = new Map<string, AccountData>();
    for (const a of data.accounts) map.set(a.id, a);
    return map;
  }, [data.accounts]);

  const activeRunway = useMemo(() => {
    return [...data.accounts]
      .filter((a) => a.enabled)
      .sort((a, b) => a.runway_days - b.runway_days);
  }, [data.accounts]);

  const groupedByDay = useMemo(() => {
    const filtered =
      accountFilter === "all"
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
      {/* Compact Runway Filter Table */}
      <section className="panel overflow-hidden rounded-xl">
        <div className="flex items-center justify-between border-b border-[var(--border)] px-6 py-4">
          <div>
            <h2 className="text-sm font-semibold text-[var(--ink)]">Queue Runway</h2>
            <p className="mt-0.5 text-xs text-[var(--ink-muted)]">
              Sorted by earliest run-out date · click an account to filter schedule
            </p>
          </div>
          {accountFilter !== "all" && (
            <button
              onClick={() => setAccountFilter("all")}
              className="rounded-md border border-[var(--border)] bg-[var(--surface-subtle)] px-2.5 py-1 text-xs font-medium text-[var(--ink-secondary)] transition hover:border-[var(--border-strong)] hover:text-[var(--ink)]"
            >
              Show all ({data.upcoming.length})
            </button>
          )}
        </div>

        <div className="grid grid-cols-1 divide-y divide-[var(--border-subtle)] sm:grid-cols-3 sm:divide-x sm:divide-y-0">
          {activeRunway.map((a) => {
            const active = accountFilter === a.id;
            const low = a.runway_days <= 2;
            return (
              <button
                key={a.id}
                onClick={() => setAccountFilter(active ? "all" : a.id)}
                className={`flex items-center justify-between border-b border-[var(--border-subtle)] px-5 py-3.5 text-left transition ${
                  active ? "bg-[var(--surface-active)]" : "hover:bg-[var(--surface-hover)]"
                }`}
              >
                <div className="min-w-0">
                  <div className="flex items-center gap-2">
                    <span className="truncate text-sm font-medium text-[var(--ink)]">{a.handle}</span>
                    {a.tiktok?.status === "synced" ? (
                      <span className="pill-sage shrink-0 rounded px-1.5 py-0.5 text-[10px] font-medium">
                        TT synced
                      </span>
                    ) : a.tiktok?.status === "empty" ? (
                      <span className="pill-rose shrink-0 rounded px-1.5 py-0.5 text-[10px] font-medium">
                        TT empty
                      </span>
                    ) : a.tiktok?.status === "behind" ? (
                      <span className="pill-amber shrink-0 rounded px-1.5 py-0.5 text-[10px] font-medium">
                        {a.tiktok.behind_count} TT behind
                      </span>
                    ) : (
                      <span className="shrink-0 text-[10px] text-[var(--ink-muted)]">IG only</span>
                    )}
                  </div>
                  <div className="mt-0.5 text-xs text-[var(--ink-muted)]">
                    {a.post_times.map(fmtTime12).join(" · ")} PT
                  </div>
                </div>
                <div className="text-right">
                  <div
                    className={`font-mono text-sm font-semibold tabular-nums ${
                      low ? "text-[var(--amber-fg)]" : "text-[var(--ink)]"
                    }`}
                  >
                    {a.runway_days.toFixed(1)}d
                  </div>
                  <div className="text-xs text-[var(--ink-muted)]">
                    {a.ready_count} · {fmtLastDate(a.last_slot)}
                  </div>
                </div>
              </button>
            );
          })}
        </div>
      </section>

      {/* Clean Day-by-Day Agenda */}
      <section className="space-y-4">
        {groupedByDay.map(([day, items]) => (
          <div key={day} className="panel overflow-hidden rounded-xl">
            <div className="flex items-center justify-between border-b border-[var(--border)] bg-[var(--surface-subtle)] px-6 py-3">
              <h3 className="text-xs font-semibold text-[var(--ink)]">{fmtDayHeader(day)}</h3>
              <span className="font-mono text-xs text-[var(--ink-muted)] tabular-nums">
                {items.length} {items.length === 1 ? "post" : "posts"}
              </span>
            </div>

            <div className="divide-y divide-[var(--border-subtle)]">
              {items.map((item) => {
                const acct = accountMap.get(item.account_id);
                const rawLine = (item.caption || item.folder).split("\n")[0];
                const title = cleanText(rawLine) || `#${item.folder}`;
                return (
                  <div
                    key={`${item.account_id}:${item.folder}:${item.scheduled_at}`}
                    className="flex items-center gap-5 px-6 py-3 text-sm transition hover:bg-[var(--surface-hover)]"
                  >
                    <span className="w-20 shrink-0 font-mono text-xs text-[var(--ink-muted)] tabular-nums">
                      {fmtTime12(item.time_pt)}
                    </span>
                    <span className="w-40 shrink-0 truncate text-xs font-medium text-[var(--ink)]">
                      {acct?.handle || item.account_id}
                    </span>
                    <span className="w-12 shrink-0 truncate font-mono text-xs text-[var(--ink-muted)]">
                      #{item.folder.split("-")[0]}
                    </span>
                    <span className="min-w-0 flex-1 truncate text-[var(--ink-secondary)]">{title}</span>
                    <span className="shrink-0 text-[11px] font-medium">
                      {item.tiktok_synced === true ? (
                        <span className="pill-sage rounded px-2 py-0.5">IG + TT</span>
                      ) : item.tiktok_synced === false ? (
                        <span className="pill-amber rounded px-2 py-0.5">Needs TT</span>
                      ) : (
                        <span className="text-[var(--ink-muted)]">IG only</span>
                      )}
                    </span>
                  </div>
                );
              })}
            </div>
          </div>
        ))}
      </section>
    </div>
  );
}
