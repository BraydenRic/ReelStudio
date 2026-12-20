import { NextResponse } from "next/server";
import { isLocalMode } from "@/lib/session";
import { loadStagingItems } from "@/lib/data";

export const dynamic = "force-dynamic";

export async function GET() {
  if (!isLocalMode()) {
    return NextResponse.json({ localMode: false, items: [] });
  }
  return NextResponse.json({ localMode: true, items: loadStagingItems() });
}
