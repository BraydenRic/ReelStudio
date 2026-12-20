import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { SESSION_COOKIE, isLocalMode, verifySessionToken } from "@/lib/session";
import { LoginCard } from "@/components/LoginCard";

export const dynamic = "force-dynamic";

export default async function LoginPage() {
  if (isLocalMode()) {
    redirect("/");
  }

  const cookieStore = await cookies();
  const session = await verifySessionToken(cookieStore.get(SESSION_COOKIE)?.value);
  if (session) {
    redirect("/");
  }

  const apiKey = process.env.NEXT_PUBLIC_FIREBASE_API_KEY || "";
  const authDomain = process.env.NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN || "";
  const projectId = process.env.NEXT_PUBLIC_FIREBASE_PROJECT_ID || "";
  const appId = process.env.NEXT_PUBLIC_FIREBASE_APP_ID || "";

  const firebaseConfig =
    apiKey && authDomain && projectId && appId
      ? { apiKey, authDomain, projectId, appId }
      : null;

  return <LoginCard firebaseConfig={firebaseConfig} />;
}
