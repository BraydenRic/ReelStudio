import { execFile } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { promisify } from "node:util";
import { NextResponse } from "next/server";
import { loadDashboardData } from "@/lib/data";

export const dynamic = "force-dynamic";

const execFileAsync = promisify(execFile);
const REPO_ROOT = path.resolve(process.cwd(), "..");

export async function GET(req: Request) {
  try {
    const url = new URL(req.url);
    if (url.searchParams.get("fetch") === "1") {
      try {
        await execFileAsync("git", ["fetch", "-q", "origin", "main"], {
          cwd: REPO_ROOT,
          timeout: 10000,
        });
        const { stdout } = await execFileAsync(
          "git",
          ["show", "origin/main:stats/dashboard-data.json"],
          { cwd: REPO_ROOT, timeout: 10000, maxBuffer: 10 * 1024 * 1024 },
        );
        const remote = JSON.parse(stdout) as { generated_at?: string };
        const local = loadDashboardData();
        if (
          remote.generated_at &&
          (!local.generated_at || remote.generated_at > local.generated_at)
        ) {
          fs.writeFileSync(
            path.join(REPO_ROOT, "stats", "dashboard-data.json"),
            stdout,
            "utf-8",
          );
        }
      } catch {
        // Offline or fetch error: fall back cleanly to local file
      }
    }
    return NextResponse.json(loadDashboardData());
  } catch (err) {
    return NextResponse.json(
      { error: err instanceof Error ? err.message : "Failed to load dashboard data" },
      { status: 500 },
    );
  }
}
