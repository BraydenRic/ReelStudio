import { NextResponse } from "next/server";
import { isLocalMode } from "@/lib/session";
import { loadDashboardData } from "@/lib/data";

export const dynamic = "force-dynamic";

export async function GET() {
  try {
    const data = loadDashboardData();
    return NextResponse.json({ ...data, localMode: isLocalMode() });
  } catch (err) {
    return NextResponse.json(
      { error: err instanceof Error ? err.message : "Failed to load dashboard data" },
      { status: 500 },
    );
  }
}
