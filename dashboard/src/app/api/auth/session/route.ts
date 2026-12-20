import { NextResponse } from "next/server";
import {
  SESSION_COOKIE,
  SESSION_MAX_AGE,
  createSessionToken,
  isAllowedEmail,
  verifyFirebaseIdToken,
} from "@/lib/session";

export async function POST(req: Request) {
  try {
    const body = (await req.json()) as { idToken?: string };
    const idToken = typeof body.idToken === "string" ? body.idToken.trim() : "";
    if (!idToken) {
      return NextResponse.json({ error: "Missing Firebase ID token." }, { status: 400 });
    }

    const user = await verifyFirebaseIdToken(idToken);
    if (!isAllowedEmail(user.email)) {
      return NextResponse.json(
        { error: `Access denied — ${user.email} is not on the authorized allowlist for this studio.` },
        { status: 403 },
      );
    }

    const sessionJwt = await createSessionToken(user);
    const res = NextResponse.json({ ok: true, email: user.email });
    res.cookies.set({
      name: SESSION_COOKIE,
      value: sessionJwt,
      httpOnly: true,
      secure: process.env.NODE_ENV === "production",
      sameSite: "lax",
      path: "/",
      maxAge: SESSION_MAX_AGE,
    });
    return res;
  } catch (err) {
    return NextResponse.json(
      { error: err instanceof Error ? err.message : "Authentication failed." },
      { status: 401 },
    );
  }
}
