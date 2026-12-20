"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  Check,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  ClipboardCopy,
  Film,
  MonitorPlay,
  RotateCcw,
  Sparkles,
  Wrench,
  XCircle,
} from "lucide-react";
import type { ReviewStatus, StagingItem } from "@/lib/types";

interface TheaterTabProps {
  initialItems: StagingItem[];
  localMode: boolean;
  onToast: (message: string) => void;
}

function statusMeta(status: ReviewStatus) {
  switch (status) {
    case "approved":
      return {
        label: "Approved",
        badge: "bg-emerald-500/15 text-emerald-300 ring-1 ring-emerald-400/30",
        dot: "bg-emerald-400",
      };
    case "fix":
      return {
        label: "Needs Fix",
        badge: "bg-amber-500/15 text-amber-300 ring-1 ring-amber-400/30",
        dot: "bg-amber-400",
      };
    case "rejected":
      return {
        label: "Rejected",
        badge: "bg-rose-500/15 text-rose-300 ring-1 ring-rose-400/30",
        dot: "bg-rose-400",
      };
    default:
      return {
        label: "Pending",
        badge: "bg-slate-800 text-slate-300 ring-1 ring-slate-700",
        dot: "bg-slate-500",
      };
  }
}

export function TheaterTab({ initialItems, localMode, onToast }: TheaterTabProps) {
  const [items, setItems] = useState<StagingItem[]>(initialItems);
  const [groupFilter, setGroupFilter] = useState<string>("all");
  const [statusFilter, setStatusFilter] = useState<ReviewStatus | "all">("all");
  const [selectedId, setSelectedId] = useState<string | null>(initialItems[0]?.id ?? null);
  const [noteDraft, setNoteDraft] = useState<string>(initialItems[0]?.decision.note ?? "");
  const [saving, setSaving] = useState(false);
  const [copied, setCopied] = useState(false);
  const videoRef = useRef<HTMLVideoElement | null>(null);

  const groups = useMemo(() => {
    const seen = new Set<string>();
    const list: string[] = [];
    for (const item of items) {
      if (!seen.has(item.group)) {
        seen.add(item.group);
        list.push(item.group);
      }
    }
    return list;
  }, [items]);

  const counts = useMemo(() => {
    const c = { all: items.length, pending: 0, approved: 0, fix: 0, rejected: 0 };
    for (const item of items) {
      c[item.decision.status] += 1;
    }
    return c;
  }, [items]);

  const filtered = useMemo(() => {
    return items.filter((item) => {
      if (groupFilter !== "all" && item.group !== groupFilter) return false;
      if (statusFilter !== "all" && item.decision.status !== statusFilter) return false;
      return true;
    });
  }, [items, groupFilter, statusFilter]);

  const activeIndex = useMemo(() => {
    if (filtered.length === 0) return -1;
    const idx = filtered.findIndex((i) => i.id === selectedId);
    return idx >= 0 ? idx : 0;
  }, [filtered, selectedId]);

  const activeItem = activeIndex >= 0 ? filtered[activeIndex] : null;

  useEffect(() => {
    if (activeItem) {
      setNoteDraft(activeItem.decision.note || "");
    }
  }, [activeItem?.id, activeItem?.decision.note]);

  const selectItem = useCallback((item: StagingItem) => {
    setSelectedId(item.id);
    setNoteDraft(item.decision.note || "");
  }, []);

  const stepSelection = useCallback(
    (delta: number) => {
      if (filtered.length === 0) return;
      const nextIdx = (activeIndex + delta + filtered.length) % filtered.length;
      const next = filtered[nextIdx];
      if (next) selectItem(next);
    },
    [activeIndex, filtered, selectItem],
  );

  const submitDecision = useCallback(
    async (status: ReviewStatus, customNote?: string) => {
      if (!activeItem || !localMode) return;
      const noteToSave = customNote !== undefined ? customNote : noteDraft;
      setSaving(true);
      try {
        const res = await fetch("/api/review", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ id: activeItem.id, status, note: noteToSave }),
        });
        if (!res.ok) throw new Error("Failed to save decision");
        const payload = (await res.json()) as {
          decision: { status: ReviewStatus; note: string; updatedAt: string };
        };
        setItems((prev) =>
          prev.map((it) => (it.id === activeItem.id ? { ...it, decision: payload.decision } : it)),
        );
        const label = statusMeta(status).label;
        onToast(`${activeItem.name} marked ${label}`);
      } catch {
        onToast("Could not save review decision");
      } finally {
        setSaving(false);
      }
    },
    [activeItem, localMode, noteDraft, onToast],
  );

  useEffect(() => {
    if (!localMode) return;
    const onKeyDown = (e: KeyboardEvent) => {
      const target = e.target as HTMLElement | null;
      if (target && (target.tagName === "INPUT" || target.tagName === "TEXTAREA" || target.tagName === "SELECT")) {
        return;
      }
      if (e.metaKey || e.ctrlKey || e.altKey) return;
      const key = e.key.toLowerCase();
      if (key === "j" || key === "arrowright") {
        e.preventDefault();
        stepSelection(1);
      } else if (key === "k" || key === "arrowleft") {
        e.preventDefault();
        stepSelection(-1);
      } else if (key === "a") {
        e.preventDefault();
        void submitDecision("approved");
      } else if (key === "f") {
        e.preventDefault();
        void submitDecision("fix");
      } else if (key === "x") {
        e.preventDefault();
        void submitDecision("rejected");
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [localMode, stepSelection, submitDecision]);

  const copySummary = async () => {
    const approved = items.filter((i) => i.decision.status === "approved");
    const fixes = items.filter((i) => i.decision.status === "fix");
    const rejected = items.filter((i) => i.decision.status === "rejected");
    const lines = [
      `APPROVED (${approved.length}): ${approved.map((i) => i.name).join(", ") || "none"}`,
      `NEEDS FIX (${fixes.length}): ${
        fixes.map((i) => (i.decision.note ? `${i.name} (${i.decision.note})` : i.name)).join(", ") || "none"
      }`,
      `REJECTED (${rejected.length}): ${
        rejected.map((i) => (i.decision.note ? `${i.name} (${i.decision.note})` : i.name)).join(", ") || "none"
      }`,
    ];
    try {
      await navigator.clipboard.writeText(lines.join("\n"));
      setCopied(true);
      onToast("Copied review summary to clipboard");
      setTimeout(() => setCopied(false), 2000);
    } catch {
      onToast("Clipboard permission unavailable");
    }
  };

  if (!localMode) {
    return (
      <div className="mx-auto max-w-2xl py-8">
        <div className="studio-card rounded-2xl p-8 text-center">
          <div className="mx-auto mb-5 flex h-14 w-14 items-center justify-center rounded-2xl bg-gradient-to-br from-sky-400/20 to-violet-400/20 ring-1 ring-sky-400/30">
            <MonitorPlay className="h-7 w-7 text-sky-300" />
          </div>
          <h2 className="text-lg font-semibold text-white">Local 1440p Screening Room</h2>
          <p className="mx-auto mt-2.5 max-w-md text-sm leading-relaxed text-slate-400">
            Raw staging `.mp4` Reels live on your studio PC so your private Vercel dashboard stays instant and
            lightweight. Open the dashboard locally to stream 1440p staging videos and mark Approve / Needs Fix / Reject.
          </p>
          <div className="mx-auto mt-6 inline-flex items-center gap-2 rounded-xl border border-slate-800 bg-slate-950/80 px-4 py-2.5 font-mono text-xs text-sky-200">
            <span>cd dashboard &amp;&amp; npm run start:local</span>
          </div>
          <p className="mt-5 text-xs text-slate-500">
            Once Reels are approved and pushed, they appear automatically in your Overview &amp; Queue Calendar everywhere.
          </p>
        </div>
      </div>
    );
  }

  if (items.length === 0) {
    return (
      <div className="mx-auto max-w-xl py-12">
        <div className="studio-card rounded-2xl p-8 text-center">
          <Film className="mx-auto h-8 w-8 text-slate-500" />
          <h2 className="mt-4 text-base font-semibold text-white">No Staged Reels Yet</h2>
          <p className="mt-2 text-sm text-slate-400">
            When new 1440p Reels are staged into your local gallery manifest, they will appear here automatically for
            1-click screening and approval.
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Top Toolbar */}
      <section className="studio-card flex flex-wrap items-center justify-between gap-4 rounded-2xl px-5 py-4">
        <div className="flex flex-wrap items-center gap-2">
          {(
            [
              ["all", `All (${counts.all})`],
              ["pending", `Pending (${counts.pending})`],
              ["approved", `Approved (${counts.approved})`],
              ["fix", `Needs Fix (${counts.fix})`],
              ["rejected", `Rejected (${counts.rejected})`],
            ] as Array<[ReviewStatus | "all", string]>
          ).map(([key, label]) => {
            const active = statusFilter === key;
            return (
              <button
                key={key}
                onClick={() => setStatusFilter(key)}
                className={`rounded-xl px-3 py-1.5 text-xs font-medium transition ${
                  active
                    ? "bg-white text-slate-950"
                    : "border border-slate-800 bg-slate-900/60 text-slate-300 hover:border-slate-600 hover:text-white"
                }`}
              >
                {label}
              </button>
            );
          })}
        </div>

        <div className="flex items-center gap-2.5">
          {groups.length > 1 && (
            <select
              value={groupFilter}
              onChange={(e) => setGroupFilter(e.target.value)}
              className="max-w-[260px] truncate rounded-xl border border-slate-700/80 bg-slate-900/90 px-3 py-1.5 text-xs font-medium text-slate-200 outline-none transition focus:border-sky-400/60"
            >
              <option value="all">All Waves ({items.length})</option>
              {groups.map((g) => (
                <option key={g} value={g}>
                  {g}
                </option>
              ))}
            </select>
          )}

          <button
            onClick={copySummary}
            className="inline-flex items-center gap-1.5 rounded-xl border border-slate-700/80 bg-slate-800/70 px-3.5 py-1.5 text-xs font-medium text-slate-200 transition hover:border-sky-400/50 hover:text-white"
          >
            {copied ? <Check className="h-3.5 w-3.5 text-emerald-400" /> : <ClipboardCopy className="h-3.5 w-3.5" />}
            <span>{copied ? "Copied" : "Copy Decisions"}</span>
          </button>
        </div>
      </section>

      {/* Main Screening Room Split */}
      {filtered.length === 0 ? (
        <div className="studio-card rounded-2xl p-10 text-center text-sm text-slate-400">
          No staged Reels match this filter.
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12 lg:items-start">
          {/* Left: Sticky 9:16 Screening Player */}
          {activeItem && (
            <div className="studio-card rounded-2xl p-5 lg:sticky lg:top-24 lg:col-span-5">
              {/* Player Header */}
              <div className="mb-3.5 flex items-start justify-between gap-3">
                <div className="min-w-0">
                  <div className="flex items-center gap-2">
                    <span className={`rounded-full px-2.5 py-0.5 text-[11px] font-medium ${statusMeta(activeItem.decision.status).badge}`}>
                      {statusMeta(activeItem.decision.status).label}
                    </span>
                    <span className="font-mono text-[11px] text-slate-400">
                      {activeIndex + 1} / {filtered.length}
                    </span>
                  </div>
                  <h3 className="mt-2 truncate text-base font-semibold text-white">{activeItem.name}</h3>
                  <p className="mt-0.5 text-xs text-slate-400">
                    {activeItem.era} · {activeItem.res} · {activeItem.dur > 0 ? `${activeItem.dur.toFixed(1)}s` : "1440p"}
                  </p>
                </div>

                <div className="flex shrink-0 items-center gap-1.5">
                  <button
                    onClick={() => stepSelection(-1)}
                    className="flex h-8 w-8 items-center justify-center rounded-lg border border-slate-700/80 bg-slate-800/70 text-slate-200 transition hover:border-slate-500 hover:text-white"
                    title="Previous (K)"
                  >
                    <ChevronLeft className="h-4 w-4" />
                  </button>
                  <button
                    onClick={() => stepSelection(1)}
                    className="flex h-8 w-8 items-center justify-center rounded-lg border border-slate-700/80 bg-slate-800/70 text-slate-200 transition hover:border-slate-500 hover:text-white"
                    title="Next (J)"
                  >
                    <ChevronRight className="h-4 w-4" />
                  </button>
                </div>
              </div>

              {/* Crisp 9:16 Video Frame */}
              <div className="relative mx-auto flex justify-center overflow-hidden rounded-2xl border border-slate-800/90 bg-black shadow-2xl">
                <video
                  key={activeItem.file}
                  ref={videoRef}
                  src={`/api/media/${encodeURIComponent(activeItem.file)}`}
                  controls
                  playsInline
                  preload="metadata"
                  className="aspect-[9/16] max-h-[46vh] w-auto object-contain"
                />
              </div>

              {/* 1-Click Decision Bar — Always Above the Fold */}
              <div className="mt-4 grid grid-cols-3 gap-2.5">
                <button
                  disabled={saving}
                  onClick={() => void submitDecision("approved")}
                  className={`flex items-center justify-center gap-1.5 rounded-xl px-3 py-2.5 text-xs font-semibold transition ${
                    activeItem.decision.status === "approved"
                      ? "bg-emerald-500 text-slate-950 shadow-lg shadow-emerald-500/20"
                      : "border border-emerald-500/30 bg-emerald-500/10 text-emerald-300 hover:bg-emerald-500/20"
                  }`}
                >
                  <CheckCircle2 className="h-4 w-4" />
                  <span>Approve</span>
                </button>
                <button
                  disabled={saving}
                  onClick={() => void submitDecision("fix")}
                  className={`flex items-center justify-center gap-1.5 rounded-xl px-3 py-2.5 text-xs font-semibold transition ${
                    activeItem.decision.status === "fix"
                      ? "bg-amber-400 text-slate-950 shadow-lg shadow-amber-400/20"
                      : "border border-amber-400/30 bg-amber-400/10 text-amber-300 hover:bg-amber-400/20"
                  }`}
                >
                  <Wrench className="h-4 w-4" />
                  <span>Needs Fix</span>
                </button>
                <button
                  disabled={saving}
                  onClick={() => void submitDecision("rejected")}
                  className={`flex items-center justify-center gap-1.5 rounded-xl px-3 py-2.5 text-xs font-semibold transition ${
                    activeItem.decision.status === "rejected"
                      ? "bg-rose-500 text-white shadow-lg shadow-rose-500/20"
                      : "border border-rose-500/30 bg-rose-500/10 text-rose-300 hover:bg-rose-500/20"
                  }`}
                >
                  <XCircle className="h-4 w-4" />
                  <span>Reject</span>
                </button>
              </div>

              {/* Revision Note */}
              <div className="mt-3 flex items-center gap-2">
                <input
                  type="text"
                  value={noteDraft}
                  onChange={(e) => setNoteDraft(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter") {
                      e.preventDefault();
                      const nextStatus =
                        activeItem.decision.status === "pending" ? "fix" : activeItem.decision.status;
                      void submitDecision(nextStatus, noteDraft);
                    }
                  }}
                  placeholder="Optional note (e.g. cut 3 glitch, great hook)…"
                  className="w-full rounded-xl border border-slate-800 bg-slate-950/70 px-3.5 py-2 text-xs text-slate-100 placeholder:text-slate-500 outline-none transition focus:border-sky-400/60"
                />
                {activeItem.decision.status !== "pending" && (
                  <button
                    disabled={saving}
                    onClick={() => void submitDecision("pending", "")}
                    title="Reset to pending"
                    className="flex h-8 w-8 shrink-0 items-center justify-center rounded-xl border border-slate-800 bg-slate-900/70 text-slate-400 transition hover:border-slate-600 hover:text-slate-200"
                  >
                    <RotateCcw className="h-3.5 w-3.5" />
                  </button>
                )}
              </div>

              {/* Description */}
              {activeItem.desc && (
                <p className="mt-3 rounded-xl bg-slate-900/70 px-3.5 py-2.5 text-xs leading-relaxed text-slate-300">
                  {activeItem.desc}
                </p>
              )}

              {/* Subtle Keyboard Legend */}
              <div className="mt-3.5 flex flex-wrap items-center justify-between gap-2 border-t border-slate-800/70 pt-3 text-[11px] text-slate-500">
                <span>Shortcuts: J/K navigate · A approve · F fix · X reject</span>
                <span className="inline-flex items-center gap-1 text-slate-400">
                  <Sparkles className="h-3 w-3 text-sky-400" />
                  Auto-saved locally
                </span>
              </div>
            </div>
          )}

          {/* Right: Clean Screening Queue */}
          <div className="space-y-2.5 lg:col-span-7">
            {filtered.map((item, idx) => {
              const selected = activeItem?.id === item.id;
              const meta = statusMeta(item.decision.status);
              return (
                <button
                  key={item.id}
                  onClick={() => selectItem(item)}
                  className={`studio-card studio-card-hover flex w-full items-start justify-between gap-4 rounded-2xl p-4 text-left ${
                    selected ? "ring-2 ring-sky-400/70 bg-slate-800/50" : ""
                  }`}
                >
                  <div className="flex items-start gap-3.5 min-w-0">
                    <span className="mt-1 w-6 shrink-0 font-mono text-xs text-slate-500 tabular-nums">
                      {String(idx + 1).padStart(2, "0")}
                    </span>
                    <div className="min-w-0">
                      <div className="flex items-center gap-2 min-w-0">
                        <span className={`h-2 w-2 shrink-0 rounded-full ${meta.dot}`} />
                        <span className="truncate text-sm font-semibold text-white">{item.name}</span>
                        <span className="shrink-0 rounded bg-slate-800/90 px-1.5 py-0.5 text-[10px] font-medium text-slate-300">
                          {item.era}
                        </span>
                      </div>
                      {item.desc && (
                        <p className="mt-1 line-clamp-2 text-xs leading-relaxed text-slate-400">{item.desc}</p>
                      )}
                      <div className="mt-2 flex flex-wrap items-center gap-2.5 text-[11px] text-slate-500">
                        <span className="truncate max-w-[240px]">{item.group}</span>
                        <span>·</span>
                        <span className="font-mono">{item.dur > 0 ? `${item.dur.toFixed(1)}s` : item.res}</span>
                        {item.decision.note && (
                          <span className="rounded-md bg-amber-400/10 px-2 py-0.5 text-amber-200">
                            Note: {item.decision.note}
                          </span>
                        )}
                      </div>
                    </div>
                  </div>

                  <span className={`shrink-0 rounded-full px-2.5 py-1 text-[11px] font-medium ${meta.badge}`}>
                    {meta.label}
                  </span>
                </button>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}
