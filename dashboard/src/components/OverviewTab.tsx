"use client";

import { useMemo, useState } from "react";
import { ArrowUpRight } from "lucide-react";
import type { DashboardData, ReelMetric } from "@/lib/types";

type SortKey = "views" | "likes" | "like_rate" | "shares" | "saved" | "recent";

function fmtNum(n: number | null | undefined): string {
  if (n === null || n === undefined) return "—";
  if (n >= 1_000_000) return `${(n / 1_000_000).toFixed(1)}M`;
  if (n >= 10_000) return `${(n / 1_000).toFixed(1)}K`;
  return n.toLocaleString();
}

function fmtPct(n: number | null | undefined): string {
  if (n === null || n === undefined) return "—";
  return `${n.toFixed(1)}%`;
}

function fmtShortDate(iso: string | null | undefined): string {
  if (!iso) return "—";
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

export function OverviewTab({ data }: { data: DashboardData }) {
  const [selectedAccount, setSelectedAccount] = useState<string>("all");
  const [sortBy, setSortBy] = useState<SortKey>("views");

  const sortedAccounts = useMemo(() => {
    return [...data.accounts].sort((a, b) => {
      if (a.enabled !== b.enabled) return a.enabled ? -1 : 1;
      return b.totals.views - a.totals.views;
    });
  }, [data.accounts]);

  const filteredReels = useMemo(() => {
    const base =
      selectedAccount === "all"
        ? data.reels
        : data.reels.filter((r) => r.account_id === selectedAccount);

    const score = (r: ReelMetric): number => {
      switch (sortBy) {
        case "views":
          return r.views ?? -1;
        case "likes":
          return r.likes ?? -1;
        case "like_rate":
          return (r.views ?? 0) >= 25 ? (r.like_rate ?? -1) : -1;
        case "shares":
          return r.shares ?? -1;
        case "saved":
          return r.saved ?? -1;
        case "recent":
          return r.posted_at ? new Date(r.posted_at).getTime() : 0;
      }
    };
    return [...base].sort((a, b) => score(b) - score(a)).slice(0, 25);
  }, [data.reels, selectedAccount, sortBy]);

  const s = data.summary;
  const selectedHandle = data.accounts.find((a) => a.id === selectedAccount)?.handle;

  return (
    <div className="space-y-8">
      {/* Single Unified Summary Strip — Zero Card Bloat */}
      <section className="panel grid grid-cols-2 divide-y divide-[#ECEAE2] rounded-xl sm:grid-cols-4 sm:divide-x sm:divide-y-0">
        <div className="px-6 py-5">
          <div className="text-xs font-medium text-zinc-500">Followers</div>
          <div className="mt-1.5 font-mono text-2xl font-semibold tracking-tight text-zinc-950 tabular-nums">
            {fmtNum(s.total_followers)}
          </div>
          <div className="mt-1 text-xs text-zinc-500">{s.active_accounts} active accounts</div>
        </div>

        <div className="px-6 py-5">
          <div className="text-xs font-medium text-zinc-500">Total Views</div>
          <div className="mt-1.5 font-mono text-2xl font-semibold tracking-tight text-zinc-950 tabular-nums">
            {fmtNum(s.total_views)}
          </div>
          <div className="mt-1 text-xs text-zinc-500">{fmtNum(s.total_reach)} unique reach</div>
        </div>

        <div className="px-6 py-5">
          <div className="text-xs font-medium text-zinc-500">Likes</div>
          <div className="mt-1.5 flex items-baseline gap-2">
            <span className="font-mono text-2xl font-semibold tracking-tight text-zinc-950 tabular-nums">
              {fmtNum(s.total_likes)}
            </span>
            {s.avg_like_rate !== null && (
              <span className="font-mono text-xs font-medium text-emerald-700 tabular-nums">
                {s.avg_like_rate.toFixed(1)}%
              </span>
            )}
          </div>
          <div className="mt-1 text-xs text-zinc-500">
            {fmtNum(s.total_shares)} shares · {fmtNum(s.total_saved)} saves
          </div>
        </div>

        <div className="px-6 py-5">
          <div className="text-xs font-medium text-zinc-500">Queued</div>
          <div className="mt-1.5 font-mono text-2xl font-semibold tracking-tight text-zinc-950 tabular-nums">
            {s.total_queued}
          </div>
          <div className="mt-1 text-xs text-zinc-500">
            Shortest runway: <span className="font-mono text-zinc-700">{s.shortest_runway_days.toFixed(1)}d</span>
          </div>
        </div>
      </section>

      {/* Clean Single Accounts Table */}
      <section className="panel overflow-hidden rounded-xl">
        <div className="flex items-center justify-between border-b border-[#ECEAE2] px-6 py-4">
          <div>
            <h2 className="text-sm font-semibold text-zinc-950">Accounts</h2>
            <p className="mt-0.5 text-xs text-zinc-500">Select an account to filter Reels below</p>
          </div>
          {selectedAccount !== "all" && (
            <button
              onClick={() => setSelectedAccount("all")}
              className="rounded-md border border-[#E2DFD7] bg-[#F7F6F2] px-2.5 py-1 text-xs font-medium text-zinc-700 transition hover:border-zinc-400 hover:text-zinc-950"
            >
              Clear filter
            </button>
          )}
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-[#ECEAE2] bg-[#FAF9F6] text-xs font-medium text-zinc-500">
                <th className="py-3 pl-6 pr-3 font-medium">Account</th>
                <th className="px-3 py-3 text-right font-medium">Followers</th>
                <th className="px-3 py-3 text-right font-medium">Views</th>
                <th className="px-3 py-3 text-right font-medium">Likes</th>
                <th className="px-3 py-3 text-right font-medium">Like %</th>
                <th className="px-3 py-3 text-right font-medium">Shares</th>
                <th className="px-3 py-3 text-right font-medium">Queued</th>
                <th className="py-3 pl-3 pr-6 text-right font-medium">Runway</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#F0EEE8]">
              {sortedAccounts.map((a) => {
                const active = selectedAccount === a.id;
                const strong = (a.totals.like_rate ?? 0) >= 8.0;
                return (
                  <tr
                    key={a.id}
                    onClick={() => setSelectedAccount(active ? "all" : a.id)}
                    className={`cursor-pointer transition ${
                      active
                        ? "bg-[#F1EFE8]"
                        : "hover:bg-[#FAF9F6]"
                    } ${!a.enabled ? "opacity-50" : ""}`}
                  >
                    <td className="py-3.5 pl-6 pr-3">
                      <div className="flex items-center gap-2.5">
                        <span
                          className={`h-1.5 w-1.5 rounded-full ${
                            active ? "bg-zinc-950" : a.enabled ? "bg-emerald-600" : "bg-zinc-400"
                          }`}
                        />
                        <div>
                          <div className="font-medium text-zinc-950">{a.handle}</div>
                          <div className="text-xs text-zinc-500">{a.niche}</div>
                        </div>
                      </div>
                    </td>
                    <td className="px-3 py-3.5 text-right font-mono text-sm text-zinc-900 tabular-nums">
                      {fmtNum(a.followers)}
                    </td>
                    <td className="px-3 py-3.5 text-right font-mono text-sm font-medium text-zinc-950 tabular-nums">
                      {fmtNum(a.totals.views)}
                    </td>
                    <td className="px-3 py-3.5 text-right font-mono text-sm text-zinc-700 tabular-nums">
                      {fmtNum(a.totals.likes)}
                    </td>
                    <td className="px-3 py-3.5 text-right font-mono text-xs tabular-nums">
                      {a.totals.like_rate !== null ? (
                        <span
                          className={
                            strong
                              ? "rounded-md bg-emerald-50 px-2 py-0.5 font-semibold text-emerald-800 ring-1 ring-emerald-200"
                              : "text-zinc-600"
                          }
                        >
                          {fmtPct(a.totals.like_rate)}
                        </span>
                      ) : (
                        <span className="text-zinc-400">—</span>
                      )}
                    </td>
                    <td className="px-3 py-3.5 text-right font-mono text-sm text-zinc-600 tabular-nums">
                      {fmtNum(a.totals.shares)}
                    </td>
                    <td className="px-3 py-3.5 text-right font-mono text-sm text-zinc-700 tabular-nums">
                      {a.ready_count}
                    </td>
                    <td className="py-3.5 pl-3 pr-6 text-right font-mono text-xs tabular-nums">
                      {a.enabled ? (
                        <span className="text-zinc-700">
                          {a.runway_days.toFixed(1)}d{" "}
                          <span className="text-zinc-400">· {fmtShortDate(a.last_slot)}</span>
                        </span>
                      ) : (
                        <span className="text-zinc-400">Paused</span>
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </section>

      {/* Top Reels Table */}
      <section className="panel overflow-hidden rounded-xl">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#ECEAE2] px-6 py-4">
          <div className="flex items-baseline gap-2">
            <h2 className="text-sm font-semibold text-zinc-950">Top Reels</h2>
            {selectedHandle && (
              <span className="text-xs font-medium text-zinc-500">· {selectedHandle}</span>
            )}
          </div>

          <div className="flex flex-wrap items-center gap-1 rounded-lg bg-[#F2F0EA] p-1">
            {(
              [
                ["views", "Views"],
                ["likes", "Likes"],
                ["like_rate", "Like %"],
                ["shares", "Shares"],
                ["saved", "Saves"],
                ["recent", "Recent"],
              ] as Array<[SortKey, string]>
            ).map(([key, label]) => (
              <button
                key={key}
                onClick={() => setSortBy(key)}
                className={`rounded-md px-2.5 py-1 text-xs font-medium transition ${
                  sortBy === key
                    ? "bg-white text-zinc-950 shadow-xs"
                    : "text-zinc-600 hover:text-zinc-950"
                }`}
              >
                {label}
              </button>
            ))}
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-[#ECEAE2] bg-[#FAF9F6] text-xs font-medium text-zinc-500">
                <th className="w-10 py-3 pl-6 pr-2 font-medium">#</th>
                <th className="px-3 py-3 font-medium">Reel</th>
                <th className="px-3 py-3 text-right font-medium">Views</th>
                <th className="px-3 py-3 text-right font-medium">Likes</th>
                <th className="px-3 py-3 text-right font-medium">Like %</th>
                <th className="px-3 py-3 text-right font-medium">Shares</th>
                <th className="px-3 py-3 text-right font-medium">Saves</th>
                <th className="px-3 py-3 text-right font-medium">Watch</th>
                <th className="w-12 py-3 pl-2 pr-6 text-right font-medium" />
              </tr>
            </thead>
            <tbody className="divide-y divide-[#F0EEE8]">
              {filteredReels.map((r, idx) => {
                const rawLine = (r.caption || r.folder).split("\n")[0];
                const title = cleanText(rawLine) || r.folder;
                const highLike = (r.like_rate ?? 0) >= 8.0;
                return (
                  <tr key={r.id} className="transition hover:bg-[#FAF9F6]">
                    <td className="py-3 pl-6 pr-2 font-mono text-xs text-zinc-400 tabular-nums">
                      {idx + 1}
                    </td>
                    <td className="max-w-md px-3 py-3">
                      <div className="truncate font-medium text-zinc-950">{title}</div>
                      <div className="mt-0.5 flex items-center gap-2 text-xs text-zinc-500">
                        <span>{r.handle}</span>
                        <span>·</span>
                        <span className="font-mono text-zinc-400">#{r.folder}</span>
                        <span>·</span>
                        <span>{fmtShortDate(r.posted_at)}</span>
                      </div>
                    </td>
                    <td className="px-3 py-3 text-right font-mono text-sm font-medium text-zinc-950 tabular-nums">
                      {fmtNum(r.views)}
                    </td>
                    <td className="px-3 py-3 text-right font-mono text-sm text-zinc-700 tabular-nums">
                      {fmtNum(r.likes)}
                    </td>
                    <td className="px-3 py-3 text-right font-mono text-xs tabular-nums">
                      <span
                        className={
                          highLike
                            ? "rounded-md bg-emerald-50 px-2 py-0.5 font-semibold text-emerald-800 ring-1 ring-emerald-200"
                            : "text-zinc-600"
                        }
                      >
                        {fmtPct(r.like_rate)}
                      </span>
                    </td>
                    <td className="px-3 py-3 text-right font-mono text-sm text-zinc-600 tabular-nums">
                      {fmtNum(r.shares)}
                    </td>
                    <td className="px-3 py-3 text-right font-mono text-sm text-zinc-600 tabular-nums">
                      {fmtNum(r.saved)}
                    </td>
                    <td className="px-3 py-3 text-right font-mono text-xs text-zinc-500 tabular-nums">
                      {r.avg_watch_sec ? `${r.avg_watch_sec.toFixed(1)}s` : "—"}
                    </td>
                    <td className="py-3 pl-2 pr-6 text-right">
                      {r.permalink ? (
                        <a
                          href={r.permalink}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-flex h-7 w-7 items-center justify-center rounded-md text-zinc-400 transition hover:bg-[#ECEAE2] hover:text-zinc-900"
                          title="Open on Instagram"
                        >
                          <ArrowUpRight className="h-3.5 w-3.5" />
                        </a>
                      ) : null}
                    </td>
                  </tr>
                );
              })}
              {filteredReels.length === 0 && (
                <tr>
                  <td colSpan={9} className="px-6 py-10 text-center text-sm text-zinc-500">
                    No posted Reels for this account yet.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
