import { NextResponse } from "next/server";
import { auth, getAllowedEmails, isLocalMode } from "@/lib/auth";

export default auth((req) => {
  // Local workstation mode: private 127.0.0.1 binding, no OAuth barrier
  if (isLocalMode()) {
    return NextResponse.next();
  }

  const { pathname } = req.nextUrl;
  if (
    pathname.startsWith("/login") ||
    pathname.startsWith("/api/auth") ||
    pathname.startsWith("/_next") ||
    pathname === "/favicon.ico"
  ) {
    return NextResponse.next();
  }

  const email = (req.auth?.user?.email || "").trim().toLowerCase();
  const allowed = getAllowedEmails();
  const authorized = Boolean(email && allowed.includes(email));

  if (!authorized) {
    if (pathname.startsWith("/api/")) {
      return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
    }
    const loginUrl = new URL("/login", req.nextUrl.origin);
    return NextResponse.redirect(loginUrl);
  }

  return NextResponse.next();
});

export const config = {
  matcher: ["/((?!_next/static|_next/image|favicon.ico).*)"],
};
