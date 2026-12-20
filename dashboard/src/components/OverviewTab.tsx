"use client";

import { useMemo, useState } from "react";
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import {
  ArrowUpRight,
  Bookmark,
  Clock,
  Eye,
  Heart,
  Share2,
  TrendingUp,
  Users,
  CalendarClock,
} from "lucide-react";
import type { AccountData, DashboardData, ReelMetric } from "@/lib/types";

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

function healthStyle(health: AccountData["health"]) {
  switch (health) {
    case "healthy":
      return { bg: "bg-emerald-500/12", text: "text-emerald-300", ring: "ring-emerald-400/25", bar: "bg-emerald-400", label: "Healthy" };
    case "warning":
      return { bg: "bg-amber-500/12", text: "text-amber-300", ring: "ring-amber-400/25", bar: "bg-amber-400", label: "Top up soon" };
    case "urgent":
      return { bg: "bg-rose-500/12", text: "text-rose-300", ring: "ring-rose-400/25", bar: "bg-rose-400", label: "Low runway" };
    default:
      return { bg: "bg-slate-500/12", text: "text-slate-400", ring: "ring-slate-500/25", bar: "bg-slate-500", label: "Paused" };
  }
}

export function OverviewTab({ data }: { data: DashboardData }) {
  const [selectedAccount, setSelectedAccount] = useState<string>("all");
  const [sortBy, setSortBy] = useState<SortKey>("views");

  const sortedAccounts = useMemo(() => {
    return [...data.accounts].sort((a, b) => {
      if (a.enabled !== b.enabled) return a.enabled ? -1 : 1;
      const scoreA = a.totals.views * 1 + a.totals.likes * 10 + (a.followers || 0) * 5;
      const scoreB = b.totals.views * 1 + b.totals.likes * 10 + (b.followers || 0) * 5;
      return scoreB - scoreA;
    });
  }, [data.accounts]);

  const barData = useMemo(() => {
    return sortedAccounts
      .filter((a) => a.enabled)
      .map((a) => ({
        name: a.handle.replace("@", ""),
        views: a.totals.views,
        likes: a.totals.likes,
        followers: a.followers || 0,
        accent: a.accent,
      }));
  }, [sortedAccounts]);

  const chartHistory = useMemo(() => {
    return data.history.map((h) => ({
      date: h.date.slice(5),
      views: h.total_views,
      likes: h.total_likes,
      followers: h.total_followers ?? 0,
    }));
  }, [data.history]);

  const filteredReels = useMemo(() => {
    const base = selectedAccount === "all"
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
    return [...base].sort((a, b) => score(b) - score(a)).slice(0, 40);
  }, [data.reels, selectedAccount, sortBy]);

  const s = data.summary;
  const kpis = [
    {
      label: "Total Followers",
      value: s.total_followers > 0 ? fmtNum(s.total_followers) : "Syncing",
      sub: `${s.active_accounts} active accounts`,
      icon: Users,
      accent: "#38BDF8",
    },
    {
      label: "Total Reel Views",
      value: fmtNum(s.total_views),
      sub: `${fmtNum(s.total_reach)} unique reach`,
      icon: Eye,
      accent: "#34D399",
    },
    {
      label: "Total Likes",
      value: fmtNum(s.total_likes),
      sub: s.avg_like_rate !== null ? `${s.avg_like_rate.toFixed(1)}% avg like rate` : `${s.total_posted} Reels posted`,
      icon: Heart,
      accent: "#FB7185",
    },
    {
      label: "Shares & Saves",
      value: `${fmtNum(s.total_shares)} / ${fmtNum(s.total_saved)}`,
      sub: "Key non-follower signals",
      icon: Share2,
      accent: "#C084FC",
    },
    {
      label: "Shortest Runway",
      value: `${s.shortest_runway_days.toFixed(1)}d`,
      sub: `${s.total_queued} Reels queued live`,
      icon: CalendarClock,
      accent: s.shortest_runway_days >= 4 ? "#34D399" : s.shortest_runway_days >= 2 ? "#FBBF24" : "#FB7185",
    },
  ];

  return (
    <div className="space-y-8">
      {/* Top KPI Strip */}
      <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-5">
        {kpis.map((k) => {
          const Icon = k.icon;
          return (
            <div key={k.label} className="studio-card studio-card-hover relative overflow-hidden rounded-2xl p-5">
              <div
                className="pointer-events-none absolute inset-x-0 top-0 h-[2px] opacity-80"
                style={{ background: `linear-gradient(90deg, ${k.accent}, transparent)` }}
              />
              <div className="flex items-center justify-between">
                <span className="text-xs font-medium tracking-wide text-slate-400">{k.label}</span>
                <div
                  className="flex h-8 w-8 items-center justify-center rounded-lg"
                  style={{ backgroundColor: `${k.accent}1A`, color: k.accent }}
                >
                  <Icon className="h-4 w-4" />
                </div>
              </div>
              <div className="mt-3 font-mono text-2xl font-semibold tracking-tight text-white tabular-nums">
                {k.value}
              </div>
              <div className="mt-1 text-xs text-slate-400">{k.sub}</div>
            </div>
          );
        })}
      </section>

      {/* 10-Account Fleet Cards */}
      <section className="space-y-4">
        <div className="flex flex-wrap items-end justify-between gap-2">
          <div>
            <h2 className="text-base font-semibold text-white">Accounts Overview</h2>
            <p className="text-xs text-slate-400">Click any account to filter the Reel leaderboard below</p>
          </div>
          {selectedAccount !== "all" && (
            <button
              onClick={() => setSelectedAccount("all")}
              className="rounded-lg border border-slate-700/80 bg-slate-800/70 px-3 py-1.5 text-xs font-medium text-slate-200 transition hover:border-slate-500"
            >
              Show all 10 accounts
            </button>
          )}
        </div>

        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-5">
          {sortedAccounts.map((a) => {
            const h = healthStyle(a.health);
            const active = selectedAccount === a.id;
            const runwayPct = Math.min(100, (a.runway_days / 7) * 100);
            const breakout = (a.totals.like_rate ?? 0) >= 8.0 && a.totals.likes >= 50;

            return (
              <button
                key={a.id}
                onClick={() => setSelectedAccount(active ? "all" : a.id)}
                className={`studio-card studio-card-hover group relative flex flex-col justify-between rounded-2xl p-5 text-left ${
                  active ? "ring-2 ring-sky-400/70" : ""
                } ${!a.enabled ? "opacity-60" : ""}`}
              >
                <div>
                  <div className="flex items-start justify-between gap-2">
                    <div className="flex items-center gap-2.5 min-w-0">
                      <span
                        className="h-2.5 w-2.5 shrink-0 rounded-full"
                        style={{ backgroundColor: a.accent, boxShadow: `0 0 12px ${a.accent}99` }}
                      />
                      <div className="min-w-0">
                        <div className="truncate text-sm font-semibold text-white">{a.handle}</div>
                        <div className="truncate text-[11px] text-slate-400">{a.niche}</div>
                      </div>
                    </div>
                    {breakout ? (
                      <span className="inline-flex shrink-0 items-center gap-1 rounded-full bg-emerald-500/15 px-2 py-0.5 text-[10px] font-semibold text-emerald-300 ring-1 ring-emerald-400/30">
                        <TrendingUp className="h-2.5 w-2.5" />
                        Hot
                      </span>
                    ) : (
                      <span className={`shrink-0 rounded-full px-2 py-0.5 text-[10px] font-medium ring-1 ${h.bg} ${h.text} ${h.ring}`}>
                        {a.enabled ? `${a.runway_days.toFixed(1)}d` : "Paused"}
                      </span>
                    )}
                  </div>

                  {/* Key Metrics */}
                  <div className="mt-4 grid grid-cols-3 gap-3 border-t border-slate-800/80 pt-3.5">
                    <div>
                      <div className="text-[10px] uppercase tracking-wider text-slate-500">Followers</div>
                      <div className="mt-0.5 font-mono text-sm font-semibold text-white tabular-nums">
                        {fmtNum(a.followers)}
                      </div>
                    </div>
                    <div>
                      <div className="text-[10px] uppercase tracking-wider text-slate-500">Views</div>
                      <div className="mt-0.5 font-mono text-sm font-semibold text-white tabular-nums">
                        {fmtNum(a.totals.views)}
                      </div>
                    </div>
                    <div>
                      <div className="text-[10px] uppercase tracking-wider text-slate-500">Likes</div>
                      <div className="mt-0.5 font-mono text-sm font-semibold text-white tabular-nums">
                        {fmtNum(a.totals.likes)}
                      </div>
                    </div>
                  </div>
                </div>

                {/* Runway Footer */}
                <div className="mt-4">
                  <div className="mb-1.5 flex items-center justify-between text-[11px]">
                    <span className="text-slate-400">
                      <span className="font-mono text-slate-200">{a.ready_count}</span> queued ·{" "}
                      <span className="font-mono text-slate-200">{a.posted_count}</span> live
                    </span>
                    <span className="font-mono text-slate-400">
                      {a.totals.like_rate !== null ? `${a.totals.like_rate.toFixed(1)}% ♥` : fmtShortDate(a.last_slot)}
                    </span>
                  </div>
                  <div className="h-1.5 w-full overflow-hidden rounded-full bg-slate-800/90">
                    <div
                      className={`h-full rounded-full transition-all ${h.bar}`}
                      style={{ width: `${a.enabled ? Math.max(8, runwayPct) : 0}%` }}
                    />
                  </div>
                </div>
              </button>
            );
          })}
        </div>
      </section>

      {/* Clean Visual Charts Row */}
      <section className="grid grid-cols-1 gap-5 lg:grid-cols-12">
        <div className="studio-card rounded-2xl p-6 lg:col-span-7">
          <div className="mb-5 flex items-center justify-between">
            <div>
              <h3 className="text-sm font-semibold text-white">Cumulative Reach & Likes Trend</h3>
              <p className="text-xs text-slate-400">Auto-captured daily snapshots from GitHub Actions</p>
            </div>
            <div className="flex items-center gap-4 text-xs">
              <span className="flex items-center gap-1.5 text-emerald-300">
                <span className="h-2 w-2 rounded-full bg-emerald-400" /> Views
              </span>
              <span className="flex items-center gap-1.5 text-sky-300">
                <span className="h-2 w-2 rounded-full bg-sky-400" /> Likes
              </span>
            </div>
          </div>
          <div className="h-60 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={chartHistory} margin={{ top: 8, right: 12, left: -12, bottom: 0 }}>
                <defs>
                  <linearGradient id="viewsGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#34D399" stopOpacity={0.35} />
                    <stop offset="100%" stopColor="#34D399" stopOpacity={0.0} />
                  </linearGradient>
                  <linearGradient id="likesGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#38BDF8" stopOpacity={0.3} />
                    <stop offset="100%" stopColor="#38BDF8" stopOpacity={0.0} />
                  </linearGradient>
                </defs>
                <CartesianGrid stroke="rgba(148,163,184,0.08)" vertical={false} />
                <XAxis dataKey="date" tick={{ fill: "#94a3b8", fontSize: 11 }} axisLine={false} tickLine={false} />
                <YAxis tick={{ fill: "#94a3b8", fontSize: 11 }} axisLine={false} tickLine={false} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: "#0f131e",
                    border: "1px solid rgba(148,163,184,0.2)",
                    borderRadius: "12px",
                    fontSize: "12px",
                  }}
                />
                <Area type="monotone" dataKey="views" stroke="#34D399" strokeWidth={2.2} fill="url(#viewsGrad)" />
                <Area type="monotone" dataKey="likes" stroke="#38BDF8" strokeWidth={2} fill="url(#likesGrad)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="studio-card rounded-2xl p-6 lg:col-span-5">
          <div className="mb-5">
            <h3 className="text-sm font-semibold text-white">Likes by Account</h3>
            <p className="text-xs text-slate-400">Live & snapshot engagement comparison</p>
          </div>
          <div className="h-60 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={barData} layout="vertical" margin={{ top: 0, right: 16, left: 20, bottom: 0 }}>
                <CartesianGrid stroke="rgba(148,163,184,0.08)" horizontal={false} />
                <XAxis type="number" tick={{ fill: "#94a3b8", fontSize: 11 }} axisLine={false} tickLine={false} />
                <YAxis
                  type="category"
                  dataKey="name"
                  width={108}
                  tick={{ fill: "#cbd5e1", fontSize: 11 }}
                  axisLine={false}
                  tickLine={false}
                />
                <Tooltip
                  cursor={{ fill: "rgba(148,163,184,0.06)" }}
                  contentStyle={{
                    backgroundColor: "#0f131e",
                    border: "1px solid rgba(148,163,184,0.2)",
                    borderRadius: "12px",
                    fontSize: "12px",
                  }}
                />
                <Bar dataKey="likes" radius={[0, 6, 6, 0]} maxBarSize={18}>
                  {barData.map((entry) => (
                    <Cell key={entry.name} fill={entry.accent} fillOpacity={0.9} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </section>

      {/* Viral Reels Leaderboard */}
      <section className="studio-card overflow-hidden rounded-2xl">
        <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-800/80 px-6 py-5">
          <div>
            <h2 className="text-base font-semibold text-white">
              Reel Performance Leaderboard
              {selectedAccount !== "all" && (
                <span className="ml-2 text-xs font-normal text-sky-300">
                  · {data.accounts.find((a) => a.id === selectedAccount)?.handle}
                </span>
              )}
            </h2>
            <p className="text-xs text-slate-400">Sorted by what drives non-follower distribution on Instagram</p>
          </div>

          <div className="flex flex-wrap items-center gap-1.5">
            {(
              [
                ["views", "Views"],
                ["likes", "Likes"],
                ["like_rate", "Like %"],
                ["shares", "Shares"],
                ["saved", "Saves"],
                ["recent", "Newest"],
              ] as Array<[SortKey, string]>
            ).map(([key, label]) => (
              <button
                key={key}
                onClick={() => setSortBy(key)}
                className={`rounded-lg px-3 py-1.5 text-xs font-medium transition ${
                  sortBy === key
                    ? "bg-sky-400/20 text-sky-200 ring-1 ring-sky-400/40"
                    : "text-slate-400 hover:bg-slate-800/70 hover:text-slate-200"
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
              <tr className="border-b border-slate-800/70 text-[11px] font-medium uppercase tracking-wider text-slate-400">
                <th className="py-3.5 pl-6 pr-3">#</th>
                <th className="px-3 py-3.5">Reel</th>
                <th className="px-3 py-3.5 text-right">Views</th>
                <th className="px-3 py-3.5 text-right">Likes</th>
                <th className="px-3 py-3.5 text-right">Like %</th>
                <th className="px-3 py-3.5 text-right">Shares</th>
                <th className="px-3 py-3.5 text-right">Saves</th>
                <th className="px-3 py-3.5 text-right">Avg Watch</th>
                <th className="py-3.5 pl-3 pr-6 text-right">Open</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/50">
              {filteredReels.map((r, idx) => {
                const firstLine = (r.caption || r.folder).split("\n")[0];
                const highLike = (r.like_rate ?? 0) >= 8.0;
                return (
                  <tr key={r.id} className="transition hover:bg-slate-800/35">
                    <td className="py-3.5 pl-6 pr-3 font-mono text-xs text-slate-500 tabular-nums">{idx + 1}</td>
                    <td className="max-w-md px-3 py-3.5">
                      <div className="flex items-center gap-2.5">
                        <span
                          className="h-2 w-2 shrink-0 rounded-full"
                          style={{ backgroundColor: r.accent }}
                        />
                        <div className="min-w-0">
                          <div className="truncate font-medium text-slate-100">{firstLine}</div>
                          <div className="mt-0.5 flex flex-wrap items-center gap-2 text-[11px] text-slate-400">
                            <span style={{ color: r.accent }}>{r.handle}</span>
                            <span>·</span>
                            <span className="font-mono text-slate-500">{r.folder}</span>
                            <span className="rounded bg-slate-800/90 px-1.5 py-0.5 text-[10px] text-slate-300">
                              {r.format}
                            </span>
                            <span>· {fmtShortDate(r.posted_at)}</span>
                          </div>
                        </div>
                      </div>
                    </td>
                    <td className="px-3 py-3.5 text-right font-mono font-medium text-white tabular-nums">
                      {fmtNum(r.views)}
                    </td>
                    <td className="px-3 py-3.5 text-right font-mono text-slate-200 tabular-nums">
                      {fmtNum(r.likes)}
                    </td>
                    <td className="px-3 py-3.5 text-right font-mono tabular-nums">
                      <span
                        className={
                          highLike
                            ? "rounded-md bg-emerald-500/15 px-2 py-0.5 text-xs font-semibold text-emerald-300"
                            : "text-slate-300"
                        }
                      >
                        {fmtPct(r.like_rate)}
                      </span>
                    </td>
                    <td className="px-3 py-3.5 text-right font-mono text-slate-300 tabular-nums">
                      {fmtNum(r.shares)}
                    </td>
                    <td className="px-3 py-3.5 text-right font-mono text-slate-300 tabular-nums">
                      <span className="inline-flex items-center justify-end gap-1">
                        {r.saved !== null && r.saved > 0 && <Bookmark className="h-3 w-3 text-violet-300" />}
                        {fmtNum(r.saved)}
                      </span>
                    </td>
                    <td className="px-3 py-3.5 text-right font-mono text-slate-300 tabular-nums">
                      {r.avg_watch_sec ? (
                        <span className="inline-flex items-center justify-end gap-1">
                          <Clock className="h-3 w-3 text-slate-500" />
                          {r.avg_watch_sec.toFixed(1)}s
                        </span>
                      ) : (
                        "—"
                      )}
                    </td>
                    <td className="py-3.5 pl-3 pr-6 text-right">
                      {r.permalink ? (
                        <a
                          href={r.permalink}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-flex h-8 w-8 items-center justify-center rounded-lg border border-slate-700/70 bg-slate-800/60 text-slate-300 transition hover:border-sky-400/50 hover:text-sky-200"
                          title="Open on Instagram"
                        >
                          <ArrowUpRight className="h-4 w-4" />
                        </a>
                      ) : (
                        <span className="text-xs text-slate-600">—</span>
                      )}
                    </td>
                  </tr>
                );
              })}
              {filteredReels.length === 0 && (
                <tr>
                  <td colSpan={9} className="px-6 py-10 text-center text-sm text-slate-400">
                    No posted Reels match this filter yet.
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
