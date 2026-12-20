import { NextResponse } from "next/server";
import { SESSION_COOKIE } from "@/lib/session";

function clearCookie(res: NextResponse): NextResponse {
  res.cookies.set({
    name: SESSION_COOKIE,
    value: "",
    httpOnly: true,
    secure: process.env.NODE_ENV === "production",
    sameSite: "lax",
    path: "/",
    maxAge: 0,
  });
  return res;
}

export async function POST() {
  return clearCookie(NextResponse.json({ ok: true }));
}

export async function GET(req: Request) {
  const url = new URL("/login", req.url);
  return clearCookie(NextResponse.redirect(url));
}
