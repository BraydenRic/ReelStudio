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
      {/* Single Unified Summary Strip */}
      <section className="panel grid grid-cols-2 divide-y divide-[var(--border)] rounded-xl sm:grid-cols-4 sm:divide-x sm:divide-y-0">
        <div className="px-6 py-5">
          <div className="text-xs font-medium text-[var(--ink-muted)]">Followers (IG + TT + YT)</div>
          <div className="mt-1.5 font-mono text-2xl font-semibold tracking-tight text-[var(--ink)] tabular-nums">
            {fmtNum(s.total_followers + (s.tiktok_followers || 0) + (s.youtube_subscribers || 0))}
          </div>
          <div className="mt-1 text-xs text-[var(--ink-muted)]">
            {fmtNum(s.total_followers)} IG · {fmtNum(s.tiktok_followers || 0)} TT · {fmtNum(s.youtube_subscribers || 0)} YT
          </div>
        </div>

        <div className="px-6 py-5">
          <div className="text-xs font-medium text-[var(--ink-muted)]">Total Views (IG + YT)</div>
          <div className="mt-1.5 font-mono text-2xl font-semibold tracking-tight text-[var(--ink)] tabular-nums">
            {fmtNum(s.total_views + (s.youtube_views || 0))}
          </div>
          <div className="mt-1 text-xs text-[var(--ink-muted)]">
            {fmtNum(s.total_views)} IG · {fmtNum(s.youtube_views || 0)} YT
          </div>
        </div>

        <div className="px-6 py-5">
          <div className="text-xs font-medium text-[var(--ink-muted)]">Likes (IG + TT + YT)</div>
          <div className="mt-1.5 flex items-baseline gap-2">
            <span className="font-mono text-2xl font-semibold tracking-tight text-[var(--ink)] tabular-nums">
              {fmtNum(s.total_likes + (s.tiktok_likes || 0) + (s.youtube_likes || 0))}
            </span>
            {s.avg_like_rate !== null && (
              <span className="font-mono text-xs font-medium text-[var(--sage-fg)] tabular-nums">
                {s.avg_like_rate.toFixed(1)}% IG
              </span>
            )}
          </div>
          <div className="mt-1 text-xs text-[var(--ink-muted)]">
            {fmtNum(s.total_likes)} IG · {fmtNum(s.tiktok_likes || 0)} TT · {fmtNum(s.youtube_likes || 0)} YT
          </div>
        </div>

        <div className="px-6 py-5">
          <div className="text-xs font-medium text-[var(--ink-muted)]">Queued</div>
          <div className="mt-1.5 font-mono text-2xl font-semibold tracking-tight text-[var(--ink)] tabular-nums">
            {s.total_queued}
          </div>
          <div className="mt-1 text-xs text-[var(--ink-muted)]">
            Shortest runway:{" "}
            <span className="font-mono text-[var(--ink-secondary)]">{s.shortest_runway_days.toFixed(1)}d</span>
          </div>
        </div>
      </section>

      {/* Clean Single Accounts Table */}
      <section className="panel overflow-hidden rounded-xl">
        <div className="flex items-center justify-between border-b border-[var(--border)] px-6 py-4">
          <div>
            <h2 className="text-sm font-semibold text-[var(--ink)]">Accounts</h2>
            <p className="mt-0.5 text-xs text-[var(--ink-muted)]">Select an account to filter Reels below</p>
          </div>
          {selectedAccount !== "all" && (
            <button
              onClick={() => setSelectedAccount("all")}
              className="rounded-md border border-[var(--border)] bg-[var(--surface-subtle)] px-2.5 py-1 text-xs font-medium text-[var(--ink-secondary)] transition hover:border-[var(--border-strong)] hover:text-[var(--ink)]"
            >
              Clear filter
            </button>
          )}
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-[var(--border)] bg-[var(--surface-subtle)] text-xs font-medium text-[var(--ink-muted)]">
                <th className="py-3 pl-6 pr-3 font-medium">Account</th>
                <th className="px-3 py-3 text-right font-medium">IG Fol</th>
                <th className="px-3 py-3 text-right font-medium">IG Views</th>
                <th className="px-3 py-3 text-right font-medium">IG Likes</th>
                <th className="px-3 py-3 text-right font-medium">IG %</th>
                <th className="px-3 py-3 text-right font-medium">TT Fol</th>
                <th className="px-3 py-3 text-right font-medium">TT Likes</th>
                <th className="px-3 py-3 text-right font-medium">YT Subs</th>
                <th className="px-3 py-3 text-right font-medium">YT Views</th>
                <th className="px-3 py-3 text-right font-medium">YT Likes</th>
                <th className="px-3 py-3 text-right font-medium">Runway</th>
                <th className="py-3 pl-3 pr-6 text-right font-medium">TT Queue</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[var(--border-subtle)]">
              {sortedAccounts.map((a) => {
                const active = selectedAccount === a.id;
                const strong = (a.totals.like_rate ?? 0) >= 8.0;
                return (
                  <tr
                    key={a.id}
                    onClick={() => setSelectedAccount(active ? "all" : a.id)}
                    className={`cursor-pointer transition ${
                      active ? "bg-[var(--surface-active)]" : "hover:bg-[var(--surface-hover)]"
                    } ${!a.enabled ? "opacity-50" : ""}`}
                  >
                    <td className="py-3.5 pl-6 pr-3">
                      <div>
                        <div className="font-medium text-[var(--ink)]">{a.handle}</div>
                        <div className="text-xs text-[var(--ink-muted)]">{a.niche}</div>
                      </div>
                    </td>
                    <td className="px-3 py-3.5 text-right font-mono text-sm text-[var(--ink-secondary)] tabular-nums">
                      {fmtNum(a.followers)}
                    </td>
                    <td className="px-3 py-3.5 text-right font-mono text-sm font-medium text-[var(--ink)] tabular-nums">
                      {fmtNum(a.totals.views)}
                    </td>
                    <td className="px-3 py-3.5 text-right font-mono text-sm text-[var(--ink-secondary)] tabular-nums">
                      {fmtNum(a.totals.likes)}
                    </td>
                    <td className="px-3 py-3.5 text-right font-mono text-xs tabular-nums">
                      {a.totals.like_rate !== null ? (
                        <span
                          className={
                            strong
                              ? "pill-sage rounded-md px-2 py-0.5 font-semibold"
                              : "text-[var(--ink-secondary)]"
                          }
                        >
                          {fmtPct(a.totals.like_rate)}
                        </span>
                      ) : (
                        <span className="text-[var(--ink-muted)]">—</span>
                      )}
                    </td>
                    <td className="px-3 py-3.5 text-right font-mono text-sm text-[var(--ink-secondary)] tabular-nums">
                      {a.tiktok?.enabled ? fmtNum(a.tiktok.followers) : <span className="text-[var(--ink-muted)]">—</span>}
                    </td>
                    <td className="px-3 py-3.5 text-right font-mono text-sm text-[var(--ink-secondary)] tabular-nums">
                      {a.tiktok?.enabled ? fmtNum(a.tiktok.likes) : <span className="text-[var(--ink-muted)]">—</span>}
                    </td>
                    <td
                      className="px-3 py-3.5 text-right font-mono text-sm text-[var(--ink-secondary)] tabular-nums"
                      onClick={(e) => {
                        if (a.youtube?.enabled && a.youtube.url) e.stopPropagation();
                      }}
                    >
                      {a.youtube?.enabled ? (
                        <a
                          href={a.youtube.url || "#"}
                          target="_blank"
                          rel="noreferrer"
                          className="transition hover:text-[var(--ink)] hover:underline"
                          title={`${a.youtube.handle || "YouTube"} · ${a.youtube.videos ?? 0} videos`}
                        >
                          {fmtNum(a.youtube.subscribers)}
                        </a>
                      ) : (
                        <span className="text-[var(--ink-muted)]">—</span>
                      )}
                    </td>
                    <td
                      className="px-3 py-3.5 text-right font-mono text-sm font-medium text-[var(--ink)] tabular-nums"
                      onClick={(e) => {
                        if (a.youtube?.enabled && a.youtube.url) e.stopPropagation();
                      }}
                    >
                      {a.youtube?.enabled ? (
                        <a
                          href={a.youtube.url || "#"}
                          target="_blank"
                          rel="noreferrer"
                          className="transition hover:underline"
                          title={`${a.youtube.handle || "YouTube"} · ${a.youtube.videos ?? 0} videos`}
                        >
                          {fmtNum(a.youtube.views)}
                        </a>
                      ) : (
                        <span className="text-[var(--ink-muted)]">—</span>
                      )}
                    </td>
                    <td className="px-3 py-3.5 text-right font-mono text-sm text-[var(--ink-secondary)] tabular-nums">
                      {a.youtube?.enabled ? fmtNum(a.youtube.likes) : <span className="text-[var(--ink-muted)]">—</span>}
                    </td>
                    <td className="px-3 py-3.5 text-right font-mono text-xs tabular-nums">
                      {a.autonomous_runway ? (
                        <span className="pill-sage inline-block rounded-md px-2 py-0.5 font-medium">
                          Autopilot
                        </span>
                      ) : a.enabled ? (
                        <span className="text-[var(--ink-secondary)]">
                          {a.runway_days.toFixed(1)}d{" "}
                          <span className="text-[var(--ink-muted)]">· {fmtShortDate(a.last_slot)}</span>
                        </span>
                      ) : (
                        <span className="text-[var(--ink-muted)]">Paused</span>
                      )}
                    </td>
                    <td
                      className="py-3.5 pl-3 pr-6 text-right text-xs"
                      title={a.tiktok?.note || ""}
                    >
                      {a.tiktok?.status === "synced" ? (
                        <span className="pill-sage inline-block rounded-md px-2 py-0.5 font-medium">
                          Synced
                        </span>
                      ) : a.tiktok?.status === "empty" ? (
                        <span className="pill-rose inline-block rounded-md px-2 py-0.5 font-medium tabular-nums">
                          Empty · {a.tiktok.behind_count}
                        </span>
                      ) : a.tiktok?.status === "behind" ? (
                        <span className="pill-amber inline-block rounded-md px-2 py-0.5 font-medium tabular-nums">
                          {a.tiktok.behind_count} behind
                        </span>
                      ) : (
                        <span className="text-[var(--ink-muted)]">IG only</span>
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
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[var(--border)] px-6 py-4">
          <div className="flex items-baseline gap-2">
            <h2 className="text-sm font-semibold text-[var(--ink)]">Top Reels</h2>
            {selectedHandle && (
              <span className="text-xs font-medium text-[var(--ink-muted)]">· {selectedHandle}</span>
            )}
          </div>

          <div className="flex flex-wrap items-center gap-1 rounded-lg bg-[var(--track)] p-1">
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
                    ? "bg-[var(--surface)] text-[var(--ink)] shadow-xs"
                    : "text-[var(--ink-secondary)] hover:text-[var(--ink)]"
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
              <tr className="border-b border-[var(--border)] bg-[var(--surface-subtle)] text-xs font-medium text-[var(--ink-muted)]">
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
            <tbody className="divide-y divide-[var(--border-subtle)]">
              {filteredReels.map((r, idx) => {
                const rawLine = (r.caption || r.folder).split("\n")[0];
                const title = cleanText(rawLine) || r.folder;
                const highLike = (r.like_rate ?? 0) >= 8.0;
                return (
                  <tr key={r.id} className="transition hover:bg-[var(--surface-hover)]">
                    <td className="py-3 pl-6 pr-2 font-mono text-xs text-[var(--ink-muted)] tabular-nums">
                      {idx + 1}
                    </td>
                    <td className="max-w-md px-3 py-3">
                      <div className="truncate font-medium text-[var(--ink)]">{title}</div>
                      <div className="mt-0.5 flex items-center gap-2 text-xs text-[var(--ink-muted)]">
                        <span>{r.handle}</span>
                        <span>·</span>
                        <span className="font-mono">#{r.folder.split("-")[0]}</span>
                        <span>·</span>
                        <span>{fmtShortDate(r.posted_at)}</span>
                      </div>
                    </td>
                    <td className="px-3 py-3 text-right font-mono text-sm font-medium text-[var(--ink)] tabular-nums">
                      {fmtNum(r.views)}
                    </td>
                    <td className="px-3 py-3 text-right font-mono text-sm text-[var(--ink-secondary)] tabular-nums">
                      {fmtNum(r.likes)}
                    </td>
                    <td className="px-3 py-3 text-right font-mono text-xs tabular-nums">
                      <span
                        className={
                          highLike
                            ? "pill-sage rounded-md px-2 py-0.5 font-semibold"
                            : "text-[var(--ink-secondary)]"
                        }
                      >
                        {fmtPct(r.like_rate)}
                      </span>
                    </td>
                    <td className="px-3 py-3 text-right font-mono text-sm text-[var(--ink-secondary)] tabular-nums">
                      {fmtNum(r.shares)}
                    </td>
                    <td className="px-3 py-3 text-right font-mono text-sm text-[var(--ink-secondary)] tabular-nums">
                      {fmtNum(r.saved)}
                    </td>
                    <td className="px-3 py-3 text-right font-mono text-xs text-[var(--ink-muted)] tabular-nums">
                      {r.avg_watch_sec ? `${r.avg_watch_sec.toFixed(1)}s` : "—"}
                    </td>
                    <td className="py-3 pl-2 pr-6 text-right">
                      {r.permalink ? (
                        <a
                          href={r.permalink}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-flex h-7 w-7 items-center justify-center rounded-md text-[var(--ink-muted)] transition hover:bg-[var(--surface-active)] hover:text-[var(--ink)]"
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
                  <td colSpan={9} className="px-6 py-10 text-center text-sm text-[var(--ink-muted)]">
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
