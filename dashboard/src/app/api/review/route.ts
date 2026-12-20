import { NextResponse } from "next/server";
import { isLocalMode } from "@/lib/session";
import { saveReviewDecision } from "@/lib/data";
import type { ReviewStatus } from "@/lib/types";

const ALLOWED: Set<ReviewStatus> = new Set(["pending", "approved", "fix", "rejected"]);

export async function POST(req: Request) {
  if (!isLocalMode()) {
    return NextResponse.json({ error: "Review edits are available in local mode only." }, { status: 403 });
  }
  try {
    const body = (await req.json()) as { id?: string; status?: ReviewStatus; note?: string };
    const id = String(body.id || "").trim();
    const status = body.status || "pending";
    const note = String(body.note || "");
    if (!id || !ALLOWED.has(status)) {
      return NextResponse.json({ error: "Invalid review payload" }, { status: 400 });
    }
    const decision = saveReviewDecision(id, status, note);
    return NextResponse.json({ ok: true, id, decision });
  } catch (err) {
    return NextResponse.json(
      { error: err instanceof Error ? err.message : "Failed to save review" },
      { status: 500 },
    );
  }
}
