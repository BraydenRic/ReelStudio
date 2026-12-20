"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  Check,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  ClipboardCopy,
  RotateCcw,
  Wrench,
  XCircle,
} from "lucide-react";
import type { ReviewStatus, StagingItem } from "@/lib/types";

interface TheaterTabProps {
  items: StagingItem[];
  onItemsChange: (next: StagingItem[]) => void;
  onToast: (message: string) => void;
}

type ViewBucket = "active" | "archive";

function cleanText(raw: string): string {
  return raw
    .replace(/[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}\u{FE0F}]/gu, "")
    .replace(/\s+/g, " ")
    .trim();
}

function statusPill(status: ReviewStatus) {
  switch (status) {
    case "approved":
      return { label: "Approved", cls: "bg-emerald-50 text-emerald-800 ring-1 ring-emerald-200" };
    case "fix":
      return { label: "Needs Fix", cls: "bg-amber-50 text-amber-800 ring-1 ring-amber-200" };
    case "rejected":
      return { label: "Rejected", cls: "bg-rose-50 text-rose-800 ring-1 ring-rose-200" };
    case "queued":
      return { label: "Queued", cls: "bg-zinc-100 text-zinc-700 ring-1 ring-zinc-200" };
    case "archived":
      return { label: "Archived", cls: "bg-zinc-100 text-zinc-500 ring-1 ring-zinc-200" };
    default:
      return { label: "Needs Review", cls: "bg-zinc-900 text-white" };
  }
}

export function TheaterTab({ items, onItemsChange, onToast }: TheaterTabProps) {
  const [bucket, setBucket] = useState<ViewBucket>("active");
  const [groupFilter, setGroupFilter] = useState<string>("all");
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [noteDraft, setNoteDraft] = useState<string>("");
  const [saving, setSaving] = useState(false);
  const [copied, setCopied] = useState(false);
  const videoRef = useRef<HTMLVideoElement | null>(null);

  const activeQueue = useMemo(
    () => items.filter((i) => i.decision.status === "pending" || i.decision.status === "approved" || i.decision.status === "fix" || i.decision.status === "rejected"),
    [items],
  );
  const archiveQueue = useMemo(
    () => items.filter((i) => i.decision.status === "queued" || i.decision.status === "archived"),
    [items],
  );

  const bucketItems = bucket === "active" ? activeQueue : archiveQueue;

  const groups = useMemo(() => {
    const seen = new Set<string>();
    const list: string[] = [];
    for (const item of bucketItems) {
      if (!seen.has(item.group)) {
        seen.add(item.group);
        list.push(item.group);
      }
    }
    return list;
  }, [bucketItems]);

  const filtered = useMemo(() => {
    if (groupFilter === "all") return bucketItems;
    return bucketItems.filter((i) => i.group === groupFilter);
  }, [bucketItems, groupFilter]);

  const activeIndex = useMemo(() => {
    if (filtered.length === 0) return -1;
    const idx = filtered.findIndex((i) => i.id === selectedId);
    return idx >= 0 ? idx : 0;
  }, [filtered, selectedId]);

  const activeItem = activeIndex >= 0 ? filtered[activeIndex] : null;

  useEffect(() => {
    setNoteDraft(activeItem?.decision.note || "");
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
      if (!activeItem) return;
      const noteToSave = customNote !== undefined ? customNote : noteDraft;
      setSaving(true);
      try {
        const res = await fetch("/api/review", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ id: activeItem.id, status, note: noteToSave }),
        });
        if (!res.ok) throw new Error("Failed");
        const payload = (await res.json()) as {
          decision: { status: ReviewStatus; note: string; updatedAt: string };
        };
        onItemsChange(
          items.map((it) => (it.id === activeItem.id ? { ...it, decision: payload.decision } : it)),
        );
        onToast(`Marked ${statusPill(status).label}`);
      } catch {
        onToast("Could not save decision");
      } finally {
        setSaving(false);
      }
    },
    [activeItem, items, noteDraft, onItemsChange, onToast],
  );

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      const target = e.target as HTMLElement | null;
      if (target && (target.tagName === "INPUT" || target.tagName === "TEXTAREA" || target.tagName === "SELECT")) {
        return;
      }
      if (e.metaKey || e.ctrlKey || e.altKey || !activeItem) return;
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
  }, [activeItem, stepSelection, submitDecision]);

  const copySummary = async () => {
    const approved = activeQueue.filter((i) => i.decision.status === "approved");
    const fixes = activeQueue.filter((i) => i.decision.status === "fix");
    const rejected = activeQueue.filter((i) => i.decision.status === "rejected");
    const lines = [
      `APPROVED (${approved.length}): ${approved.map((i) => cleanText(i.name)).join(", ") || "none"}`,
      `NEEDS FIX (${fixes.length}): ${
        fixes.map((i) => (i.decision.note ? `${cleanText(i.name)} (${i.decision.note})` : cleanText(i.name))).join(", ") || "none"
      }`,
      `REJECTED (${rejected.length}): ${
        rejected.map((i) => (i.decision.note ? `${cleanText(i.name)} (${i.decision.note})` : cleanText(i.name))).join(", ") || "none"
      }`,
    ];
    try {
      await navigator.clipboard.writeText(lines.join("\n"));
      setCopied(true);
      onToast("Copied decisions to clipboard");
      setTimeout(() => setCopied(false), 2000);
    } catch {
      onToast("Clipboard unavailable");
    }
  };

  return (
    <div className="space-y-6">
      {/* Clean Header Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-1 rounded-lg bg-[#ECEAE2] p-1">
          <button
            onClick={() => {
              setBucket("active");
              setGroupFilter("all");
            }}
            className={`rounded-md px-3 py-1.5 text-xs font-medium transition ${
              bucket === "active"
                ? "bg-white text-zinc-950 shadow-xs"
                : "text-zinc-600 hover:text-zinc-950"
            }`}
          >
            Needs Review <span className="ml-1 font-mono text-zinc-400">{activeQueue.length}</span>
          </button>
          <button
            onClick={() => {
              setBucket("archive");
              setGroupFilter("all");
            }}
            className={`rounded-md px-3 py-1.5 text-xs font-medium transition ${
              bucket === "archive"
                ? "bg-white text-zinc-950 shadow-xs"
                : "text-zinc-600 hover:text-zinc-950"
            }`}
          >
            Past &amp; Queued Archive{" "}
            <span className="ml-1 font-mono text-zinc-400">{archiveQueue.length}</span>
          </button>
        </div>

        <div className="flex items-center gap-2">
          {groups.length > 1 && (
            <select
              value={groupFilter}
              onChange={(e) => setGroupFilter(e.target.value)}
              className="max-w-[260px] truncate rounded-lg border border-[#E2DFD7] bg-white px-3 py-1.5 text-xs font-medium text-zinc-700 outline-none focus:border-zinc-500"
            >
              <option value="all">All batches ({bucketItems.length})</option>
              {groups.map((g) => (
                <option key={g} value={g}>
                  {cleanText(g)}
                </option>
              ))}
            </select>
          )}
          {activeQueue.length > 0 && (
            <button
              onClick={copySummary}
              className="inline-flex items-center gap-1.5 rounded-lg border border-[#E2DFD7] bg-white px-3 py-1.5 text-xs font-medium text-zinc-700 transition hover:border-zinc-400 hover:text-zinc-950"
            >
              {copied ? <Check className="h-3.5 w-3.5 text-emerald-700" /> : <ClipboardCopy className="h-3.5 w-3.5" />}
              <span>{copied ? "Copied" : "Copy Decisions"}</span>
            </button>
          )}
        </div>
      </div>

      {/* Empty Active Queue State */}
      {filtered.length === 0 ? (
        <div className="panel rounded-xl px-8 py-16 text-center">
          <CheckCircle2 className="mx-auto h-7 w-7 text-emerald-700" />
          <h2 className="mt-3 text-base font-semibold text-zinc-950">All caught up</h2>
          <p className="mx-auto mt-1.5 max-w-sm text-sm text-zinc-500">
            Zero new Reels waiting for review. Everything you already approved is queued and archived.
          </p>
          {archiveQueue.length > 0 && bucket === "active" && (
            <button
              onClick={() => setBucket("archive")}
              className="mt-5 rounded-lg border border-[#E2DFD7] bg-[#F7F6F2] px-3.5 py-2 text-xs font-medium text-zinc-700 transition hover:border-zinc-400 hover:text-zinc-950"
            >
              Browse past &amp; queued archive ({archiveQueue.length})
            </button>
          )}
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12 lg:items-start">
          {/* Left Sticky Player */}
          {activeItem && (
            <div className="panel rounded-xl p-5 lg:sticky lg:top-20 lg:col-span-5">
              <div className="mb-3 flex items-start justify-between gap-3">
                <div className="min-w-0">
                  <div className="flex items-center gap-2">
                    <span className={`rounded-md px-2 py-0.5 text-[11px] font-medium ${statusPill(activeItem.decision.status).cls}`}>
                      {statusPill(activeItem.decision.status).label}
                    </span>
                    <span className="font-mono text-xs text-zinc-400 tabular-nums">
                      {activeIndex + 1} / {filtered.length}
                    </span>
                  </div>
                  <h3 className="mt-2 truncate text-sm font-semibold text-zinc-950">
                    {cleanText(activeItem.name)}
                  </h3>
                  <p className="mt-0.5 text-xs text-zinc-500">
                    {activeItem.res} · {activeItem.dur > 0 ? `${activeItem.dur.toFixed(1)}s` : "1440p"}
                  </p>
                </div>

                <div className="flex shrink-0 items-center gap-1">
                  <button
                    onClick={() => stepSelection(-1)}
                    className="flex h-8 w-8 items-center justify-center rounded-lg border border-[#E2DFD7] bg-[#F7F6F2] text-zinc-700 transition hover:border-zinc-400 hover:text-zinc-950"
                    title="Previous (K)"
                  >
                    <ChevronLeft className="h-4 w-4" />
                  </button>
                  <button
                    onClick={() => stepSelection(1)}
                    className="flex h-8 w-8 items-center justify-center rounded-lg border border-[#E2DFD7] bg-[#F7F6F2] text-zinc-700 transition hover:border-zinc-400 hover:text-zinc-950"
                    title="Next (J)"
                  >
                    <ChevronRight className="h-4 w-4" />
                  </button>
                </div>
              </div>

              <div className="mx-auto flex justify-center overflow-hidden rounded-xl bg-zinc-950">
                <video
                  key={activeItem.file}
                  ref={videoRef}
                  src={`/api/media/${encodeURIComponent(activeItem.file)}`}
                  controls
                  playsInline
                  preload="metadata"
                  className="aspect-[9/16] max-h-[48vh] w-auto object-contain"
                />
              </div>

              <div className="mt-4 grid grid-cols-3 gap-2">
                <button
                  disabled={saving}
                  onClick={() => void submitDecision("approved")}
                  className={`inline-flex items-center justify-center gap-1.5 rounded-lg px-3 py-2 text-xs font-medium transition ${
                    activeItem.decision.status === "approved"
                      ? "bg-emerald-700 text-white"
                      : "border border-[#E2DFD7] bg-white text-zinc-800 hover:border-emerald-600 hover:text-emerald-800"
                  }`}
                >
                  <CheckCircle2 className="h-3.5 w-3.5" />
                  <span>Approve</span>
                </button>
                <button
                  disabled={saving}
                  onClick={() => void submitDecision("fix")}
                  className={`inline-flex items-center justify-center gap-1.5 rounded-lg px-3 py-2 text-xs font-medium transition ${
                    activeItem.decision.status === "fix"
                      ? "bg-amber-600 text-white"
                      : "border border-[#E2DFD7] bg-white text-zinc-800 hover:border-amber-600 hover:text-amber-800"
                  }`}
                >
                  <Wrench className="h-3.5 w-3.5" />
                  <span>Fix</span>
                </button>
                <button
                  disabled={saving}
                  onClick={() => void submitDecision("rejected")}
                  className={`inline-flex items-center justify-center gap-1.5 rounded-lg px-3 py-2 text-xs font-medium transition ${
                    activeItem.decision.status === "rejected"
                      ? "bg-rose-700 text-white"
                      : "border border-[#E2DFD7] bg-white text-zinc-800 hover:border-rose-600 hover:text-rose-800"
                  }`}
                >
                  <XCircle className="h-3.5 w-3.5" />
                  <span>Reject</span>
                </button>
              </div>

              <div className="mt-2.5 flex items-center gap-2">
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
                  placeholder="Optional revision note (Enter to save)…"
                  className="w-full rounded-lg border border-[#E2DFD7] bg-[#FAF9F6] px-3 py-2 text-xs text-zinc-900 placeholder:text-zinc-400 outline-none focus:border-zinc-500 focus:bg-white"
                />
                {activeItem.decision.status !== "pending" && (
                  <button
                    disabled={saving}
                    onClick={() => void submitDecision("pending", "")}
                    title="Move back to Needs Review"
                    className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg border border-[#E2DFD7] bg-white text-zinc-500 transition hover:border-zinc-400 hover:text-zinc-900"
                  >
                    <RotateCcw className="h-3.5 w-3.5" />
                  </button>
                )}
              </div>

              {activeItem.desc && (
                <p className="mt-3 rounded-lg bg-[#FAF9F6] px-3 py-2 text-xs leading-relaxed text-zinc-600">
                  {activeItem.desc}
                </p>
              )}
            </div>
          )}

          {/* Right Clean List */}
          <div className="panel divide-y divide-[#F0EEE8] overflow-hidden rounded-xl lg:col-span-7">
            {filtered.map((item, idx) => {
              const selected = activeItem?.id === item.id;
              const pill = statusPill(item.decision.status);
              return (
                <button
                  key={item.id}
                  onClick={() => selectItem(item)}
                  className={`flex w-full items-start justify-between gap-4 px-5 py-3.5 text-left transition ${
                    selected ? "bg-[#F1EFE8]" : "hover:bg-[#FAF9F6]"
                  }`}
                >
                  <div className="flex items-start gap-3 min-w-0">
                    <span className="mt-0.5 w-6 shrink-0 font-mono text-xs text-zinc-400 tabular-nums">
                      {String(idx + 1).padStart(2, "0")}
                    </span>
                    <div className="min-w-0">
                      <div className="truncate text-sm font-medium text-zinc-950">
                        {cleanText(item.name)}
                      </div>
                      <div className="mt-0.5 flex items-center gap-2 text-xs text-zinc-500">
                        <span className="truncate max-w-[260px]">{cleanText(item.group)}</span>
                        <span>·</span>
                        <span className="font-mono">{item.dur > 0 ? `${item.dur.toFixed(1)}s` : item.res}</span>
                      </div>
                      {item.decision.note && (
                        <div className="mt-1 text-xs text-amber-800">Note: {item.decision.note}</div>
                      )}
                    </div>
                  </div>

                  <span className={`shrink-0 rounded-md px-2 py-0.5 text-[11px] font-medium ${pill.cls}`}>
                    {pill.label}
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
