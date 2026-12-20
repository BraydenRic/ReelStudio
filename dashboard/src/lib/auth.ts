import NextAuth from "next-auth";
import GitHub from "next-auth/providers/github";
import Google from "next-auth/providers/google";

export const isLocalMode = (): boolean =>
  process.env.DASHBOARD_LOCAL_MODE === "true" && process.env.VERCEL !== "1";

export function getAllowedEmails(): string[] {
  const raw = process.env.ALLOWED_EMAILS || "";
  return raw
    .split(",")
    .map((s) => s.trim().toLowerCase())
    .filter(Boolean);
}

const providers = [];
if (process.env.GOOGLE_CLIENT_ID && process.env.GOOGLE_CLIENT_SECRET) {
  providers.push(
    Google({
      clientId: process.env.GOOGLE_CLIENT_ID,
      clientSecret: process.env.GOOGLE_CLIENT_SECRET,
    }),
  );
}
if (process.env.GITHUB_ID && process.env.GITHUB_SECRET) {
  providers.push(
    GitHub({
      clientId: process.env.GITHUB_ID,
      clientSecret: process.env.GITHUB_SECRET,
    }),
  );
}

export const { handlers, auth, signIn, signOut } = NextAuth({
  providers,
  pages: {
    signIn: "/login",
    error: "/login",
  },
  callbacks: {
    async signIn({ user }) {
      const allowed = getAllowedEmails();
      // Fail-closed in hosted mode: require an explicit ALLOWED_EMAILS allowlist
      if (allowed.length === 0) return false;
      const email = (user.email || "").trim().toLowerCase();
      return Boolean(email && allowed.includes(email));
    },
    async session({ session }) {
      return session;
    },
  },
  trustHost: true,
});
