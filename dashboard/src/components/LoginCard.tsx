"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { getRedirectResult, signInWithPopup, signInWithRedirect, signOut } from "firebase/auth";
import { Loader2, Lock, Sparkles } from "lucide-react";
import { getFirebaseClient, type PublicFirebaseConfig } from "@/lib/firebase-client";

interface LoginCardProps {
  firebaseConfig: PublicFirebaseConfig | null;
}

export function LoginCard({ firebaseConfig }: LoginCardProps) {
  const router = useRouter();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const exchangeToken = async (idToken: string) => {
    const res = await fetch("/api/auth/session", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ idToken }),
    });
    const data = (await res.json()) as { ok?: boolean; error?: string };
    if (!res.ok || !data.ok) {
      throw new Error(data.error || "Sign-in was denied.");
    }
    router.replace("/");
    router.refresh();
  };

  // Complete sign-in if redirected back on mobile Safari / popup-blocked browser
  useEffect(() => {
    if (!firebaseConfig) return;
    let active = true;
    const { auth } = getFirebaseClient(firebaseConfig);
    getRedirectResult(auth)
      .then(async (result) => {
        if (!active || !result?.user) return;
        setBusy(true);
        try {
          const token = await result.user.getIdToken(true);
          await exchangeToken(token);
        } catch (err) {
          await signOut(auth).catch(() => {});
          if (active) setError(err instanceof Error ? err.message : "Sign-in failed.");
        } finally {
          if (active) setBusy(false);
        }
      })
      .catch(() => {
        // ignore idle redirect check errors
      });
    return () => {
      active = false;
    };
  }, [firebaseConfig]);

  const handleGoogleSignIn = async () => {
    if (!firebaseConfig) return;
    setError(null);
    setBusy(true);
    const { auth, googleProvider } = getFirebaseClient(firebaseConfig);
    try {
      const result = await signInWithPopup(auth, googleProvider);
      const idToken = await result.user.getIdToken(true);
      await exchangeToken(idToken);
    } catch (err) {
      const code = (err as { code?: string })?.code || "";
      if (code === "auth/popup-blocked" || code === "auth/operation-not-supported-in-this-environment") {
        await signInWithRedirect(auth, googleProvider);
        return;
      }
      if (code === "auth/popup-closed-by-user" || code === "auth/cancelled-popup-request") {
        setBusy(false);
        return;
      }
      if (code === "auth/unauthorized-domain") {
        setError("Add this domain under Firebase Console → Authentication → Settings → Authorized domains.");
      } else {
        await signOut(auth).catch(() => {});
        setError(err instanceof Error ? err.message : "Could not sign in with Google.");
      }
      setBusy(false);
    }
  };

  return (
    <main className="flex min-h-screen items-center justify-center p-6">
      <div className="studio-card w-full max-w-md rounded-2xl p-8 shadow-2xl">
        <div className="mb-6 flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-gradient-to-br from-sky-400/20 via-indigo-400/20 to-violet-400/20 ring-1 ring-sky-400/30">
            <Sparkles className="h-5 w-5 text-sky-300" />
          </div>
          <div>
            <h1 className="text-lg font-semibold tracking-tight text-white">Studio Command</h1>
            <p className="text-xs text-slate-400">Private 10-Account Reels Dashboard</p>
          </div>
        </div>

        <p className="mb-6 text-sm leading-relaxed text-slate-300">
          Sign in with your authorized Google account to view live Instagram analytics, follower trends, and queue
          schedules.
        </p>

        {error && (
          <div className="mb-5 rounded-xl border border-rose-500/30 bg-rose-500/10 px-4 py-3 text-xs leading-relaxed text-rose-200">
            {error}
          </div>
        )}

        {firebaseConfig ? (
          <button
            type="button"
            disabled={busy}
            onClick={() => void handleGoogleSignIn()}
            className="flex w-full items-center justify-center gap-3 rounded-xl bg-white px-4 py-3 text-sm font-semibold text-slate-950 shadow-lg transition hover:bg-slate-100 disabled:opacity-60"
          >
            {busy ? (
              <Loader2 className="h-4 w-4 animate-spin text-slate-700" />
            ) : (
              <svg className="h-4 w-4" viewBox="0 0 24 24" aria-hidden="true">
                <path
                  fill="#4285F4"
                  d="M23.49 12.27c0-.79-.07-1.54-.2-2.27H12v4.3h6.45a5.52 5.52 0 0 1-2.4 3.62v3h3.88c2.27-2.09 3.56-5.17 3.56-8.65z"
                />
                <path
                  fill="#34A853"
                  d="M12 24c3.24 0 5.95-1.07 7.93-2.9l-3.88-3c-1.07.72-2.45 1.15-4.05 1.15-3.12 0-5.76-2.11-6.7-4.94H1.3v3.09A12 12 0 0 0 12 24z"
                />
                <path
                  fill="#FBBC05"
                  d="M5.3 14.31A7.2 7.2 0 0 1 4.92 12c0-.8.14-1.58.38-2.31V6.6H1.3A12 12 0 0 0 0 12c0 1.94.46 3.77 1.3 5.4l4-3.09z"
                />
                <path
                  fill="#EA4335"
                  d="M12 4.75c1.76 0 3.34.61 4.58 1.8l3.43-3.43C17.95 1.19 15.24 0 12 0A12 12 0 0 0 1.3 6.6l4 3.09c.94-2.83 3.58-4.94 6.7-4.94z"
                />
              </svg>
            )}
            <span>{busy ? "Verifying account…" : "Continue with Google"}</span>
          </button>
        ) : (
          <div className="rounded-xl border border-amber-400/30 bg-amber-400/10 p-4 text-xs leading-relaxed text-amber-200">
            Configure <code className="font-mono">NEXT_PUBLIC_FIREBASE_*</code>,{" "}
            <code className="font-mono">ALLOWED_EMAILS</code>, and <code className="font-mono">AUTH_SECRET</code> in
            Vercel Environment Variables.
          </div>
        )}

        <div className="mt-6 flex items-center gap-2 border-t border-slate-800/80 pt-5 text-xs text-slate-500">
          <Lock className="h-3.5 w-3.5" />
          <span>Firebase Google Auth · Strict email allowlist</span>
        </div>
      </div>
    </main>
  );
}
