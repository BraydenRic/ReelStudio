import { execFile } from "node:child_process";
import { promisify } from "node:util";
import { NextResponse } from "next/server";

const execFileAsync = promisify(execFile);

export async function POST() {
  try {
    await execFileAsync("gh", ["workflow", "run", "stats-sync.yml", "--repo", "BraydenRic/BibleVerseDaily"], {
      timeout: 15000,
    });
    return NextResponse.json({
      ok: true,
      message: "Triggered GitHub Actions live stats sync across all 10 accounts (~90s).",
    });
  } catch (err) {
    return NextResponse.json(
      { error: err instanceof Error ? err.message : "Failed to trigger sync" },
      { status: 500 },
    );
  }
}
