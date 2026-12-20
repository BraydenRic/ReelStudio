import { redirect } from "next/navigation";
import { auth, isLocalMode, signIn } from "@/lib/auth";
import { Lock, Sparkles } from "lucide-react";

export default async function LoginPage({
  searchParams,
}: {
  searchParams: Promise<{ error?: string }>;
}) {
  if (isLocalMode()) {
    redirect("/");
  }
  const session = await auth();
  if (session?.user?.email) {
    redirect("/");
  }

  const params = await searchParams;
  const hasGoogle = Boolean(process.env.GOOGLE_CLIENT_ID && process.env.GOOGLE_CLIENT_SECRET);
  const hasGitHub = Boolean(process.env.GITHUB_ID && process.env.GITHUB_SECRET);
  const errorMsg =
    params.error === "AccessDenied"
      ? "That email is not on the authorized allowlist for this studio."
      : params.error
        ? "Sign-in failed. Please try again with your authorized email."
        : null;

  return (
    <main className="flex min-h-screen items-center justify-center p-6">
      <div className="studio-card w-full max-w-md rounded-2xl p-8 shadow-2xl">
        <div className="mb-6 flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-gradient-to-br from-sky-400/20 to-violet-400/20 ring-1 ring-sky-400/30">
            <Sparkles className="h-5 w-5 text-sky-300" />
          </div>
          <div>
            <h1 className="text-lg font-semibold tracking-tight text-white">Studio Command</h1>
            <p className="text-xs text-slate-400">Private 10-Account Reels Dashboard</p>
          </div>
        </div>

        <p className="mb-6 text-sm leading-relaxed text-slate-300">
          Sign in with your authorized email to view live Instagram analytics, follower trends, and queue schedules.
        </p>

        {errorMsg && (
          <div className="mb-5 rounded-xl border border-rose-500/30 bg-rose-500/10 px-4 py-3 text-sm text-rose-200">
            {errorMsg}
          </div>
        )}

        <div className="space-y-3">
          {hasGoogle && (
            <form
              action={async () => {
                "use server";
                await signIn("google", { redirectTo: "/" });
              }}
            >
              <button
                type="submit"
                className="flex w-full items-center justify-center gap-2.5 rounded-xl bg-white px-4 py-3 text-sm font-semibold text-slate-950 transition hover:bg-slate-100"
              >
                Continue with Google
              </button>
            </form>
          )}

          {hasGitHub && (
            <form
              action={async () => {
                "use server";
                await signIn("github", { redirectTo: "/" });
              }}
            >
              <button
                type="submit"
                className="flex w-full items-center justify-center gap-2.5 rounded-xl border border-slate-700/80 bg-slate-800/70 px-4 py-3 text-sm font-semibold text-white transition hover:border-slate-500 hover:bg-slate-800"
              >
                Continue with GitHub
              </button>
            </form>
          )}

          {!hasGoogle && !hasGitHub && (
            <div className="rounded-xl border border-amber-400/30 bg-amber-400/10 p-4 text-xs leading-relaxed text-amber-200">
              Configure <code className="font-mono">GOOGLE_CLIENT_ID</code> /{" "}
              <code className="font-mono">GOOGLE_CLIENT_SECRET</code> (or GitHub OAuth) +{" "}
              <code className="font-mono">ALLOWED_EMAILS</code> and <code className="font-mono">AUTH_SECRET</code> in
              Vercel Environment Variables.
            </div>
          )}
        </div>

        <div className="mt-6 flex items-center gap-2 border-t border-slate-800/80 pt-5 text-xs text-slate-500">
          <Lock className="h-3.5 w-3.5" />
          <span>Email-locked access · Zero public routes</span>
        </div>
      </div>
    </main>
  );
}
