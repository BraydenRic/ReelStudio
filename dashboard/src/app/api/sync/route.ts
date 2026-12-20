import { execFile } from "node:child_process";
import { promisify } from "node:util";
import { NextResponse } from "next/server";
import { isLocalMode } from "@/lib/session";

const execFileAsync = promisify(execFile);

export async function POST() {
  if (!isLocalMode()) {
    return NextResponse.json({ error: "Sync trigger is available in local mode only." }, { status: 403 });
  }
  try {
    await execFileAsync("gh", ["workflow", "run", "stats-sync.yml", "--repo", "BraydenRic/BibleVerseDaily"], {
      timeout: 15000,
    });
    return NextResponse.json({
      ok: true,
      message: "Triggered GitHub Actions live stats sync across all 10 accounts (~45s).",
    });
  } catch (err) {
    return NextResponse.json(
      { error: err instanceof Error ? err.message : "Failed to trigger sync" },
      { status: 500 },
    );
  }
}
