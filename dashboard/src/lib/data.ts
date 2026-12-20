import fs from "node:fs";
import path from "node:path";
import type { DashboardData, ReviewDecision, StagingItem } from "@/lib/types";

const REPO_ROOT = path.resolve(process.cwd(), "..");
const STATS_FILE = path.join(REPO_ROOT, "stats", "dashboard-data.json");
const TIKTOK_FILE = path.join(REPO_ROOT, "stats", "tiktok-queue.json");
const GALLERY_DIR = process.env.STUDIO_GALLERY_DIR || "/home/lm1/88lab/viral_dances_gallery";
const REVIEWS_FILE =
  process.env.STUDIO_REVIEWS_FILE ||
  "/home/lm1/88lab/overnight_marathon/review_decisions.json";

export function loadDashboardData(): DashboardData {
  if (!fs.existsSync(STATS_FILE)) {
    throw new Error("stats/dashboard-data.json not found — run scripts/sync_dashboard_stats.py");
  }
  const data = JSON.parse(fs.readFileSync(STATS_FILE, "utf-8")) as DashboardData;
  if (fs.existsSync(TIKTOK_FILE)) {
    try {
      const ttRaw = JSON.parse(fs.readFileSync(TIKTOK_FILE, "utf-8")) as {
        accounts?: Record<
          string,
          {
            enabled?: boolean;
            method?: string;
            synced_through?: string | null;
            synced_folders?: string[];
            note?: string;
          }
        >;
      };
      const ttMap = ttRaw.accounts || {};
      const todayPt = new Date().toLocaleDateString("en-CA", { timeZone: "America/Los_Angeles" });
      const behindByAcct: Record<string, number> = {};

      data.upcoming = data.upcoming.map((u) => {
        const cfg = ttMap[u.account_id];
        if (!cfg?.enabled) {
          return { ...u, tiktok_synced: null };
        }
        const synced = (cfg.synced_folders || []).includes(u.folder);
        if (!synced) behindByAcct[u.account_id] = (behindByAcct[u.account_id] || 0) + 1;
        return { ...u, tiktok_synced: synced };
      });

      data.accounts = data.accounts.map((a) => {
        const cfg = ttMap[a.id];
        if (!cfg?.enabled) {
          return {
            ...a,
            tiktok: {
              enabled: false,
              handle: null,
              status: "ig_only",
              method: "none",
              behind_count: 0,
              synced_through: null,
              note: cfg?.note || "Instagram only",
              followers: null,
              likes: null,
              videos: null,
            },
          };
        }
        const behind = behindByAcct[a.id] || 0;
        const status =
          behind === 0
            ? "synced"
            : cfg.synced_through && cfg.synced_through <= todayPt
              ? "empty"
              : "behind";
        return {
          ...a,
          tiktok: {
            ...a.tiktok,
            enabled: true,
            status,
            method: cfg.method || "tiktok_studio",
            behind_count: behind,
            synced_through: cfg.synced_through ?? null,
            note: cfg.note || "",
          },
        };
      });
    } catch {
      // ignore malformed tiktok-queue.json
    }
  }
  return data;
}

export function loadReviewDecisions(): Record<string, ReviewDecision> {
  try {
    if (fs.existsSync(REVIEWS_FILE)) {
      return JSON.parse(fs.readFileSync(REVIEWS_FILE, "utf-8")) as Record<string, ReviewDecision>;
    }
  } catch {
    // ignore corrupt/missing file
  }
  return {};
}

export function saveReviewDecision(id: string, status: ReviewDecision["status"], note: string): ReviewDecision {
  const all = loadReviewDecisions();
  const next: ReviewDecision = {
    status,
    note: note.trim(),
    updatedAt: new Date().toISOString(),
  };
  all[id] = next;
  fs.mkdirSync(path.dirname(REVIEWS_FILE), { recursive: true });
  fs.writeFileSync(REVIEWS_FILE, JSON.stringify(all, null, 2) + "\n", "utf-8");
  return next;
}

export function loadStagingItems(): StagingItem[] {
  const manifestPath = path.join(GALLERY_DIR, "manifest.json");
  if (!fs.existsSync(manifestPath)) return [];
  const raw = JSON.parse(fs.readFileSync(manifestPath, "utf-8")) as Array<Record<string, unknown>>;
  const decisions = loadReviewDecisions();
  return raw
    .filter((item) => typeof item.file === "string" && fs.existsSync(path.join(GALLERY_DIR, item.file)))
    .map((item) => {
      const id = String(item.id || item.file);
      return {
        id,
        group: String(item.group || "STAGING"),
        name: String(item.name || id),
        era: String(item.era || "1440P"),
        desc: String(item.desc || ""),
        res: String(item.res || "1440x2560"),
        dur: Number(item.dur || 0),
        file: String(item.file),
        decision: decisions[id] || { status: "pending", note: "", updatedAt: "" },
      };
    });
}

export function resolveSafeMediaPath(fileName: string): string | null {
  const clean = path.basename(fileName);
  if (clean !== fileName || clean.includes("..")) return null;
  const full = path.join(GALLERY_DIR, clean);
  if (!fs.existsSync(full)) return null;
  return full;
}
