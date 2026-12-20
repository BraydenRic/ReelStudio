import { execFile } from "node:child_process";
import path from "node:path";
import { promisify } from "node:util";
import { NextResponse } from "next/server";

const execFileAsync = promisify(execFile);
const REPO_ROOT = path.resolve(process.cwd(), "..");

export async function POST() {
  try {
    await execFileAsync("gh", ["workflow", "run", "stats-sync.yml"], {
      cwd: REPO_ROOT,
      timeout: 15000,
    });
    return NextResponse.json({
      ok: true,
      message: "Triggered GitHub Actions live stats sync across all 10 accounts (~1m50s).",
    });
  } catch (err) {
    return NextResponse.json(
      { error: err instanceof Error ? err.message : "Failed to trigger sync" },
      { status: 500 },
    );
  }
}
