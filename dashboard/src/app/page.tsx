import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { SESSION_COOKIE, isLocalMode, verifySessionToken } from "@/lib/session";
import { loadDashboardData, loadStagingItems } from "@/lib/data";
import { DashboardShell } from "@/components/DashboardShell";

export const dynamic = "force-dynamic";

export default async function HomePage() {
  const localMode = isLocalMode();
  let userEmail: string | null = null;

  if (!localMode) {
    const cookieStore = await cookies();
    const session = await verifySessionToken(cookieStore.get(SESSION_COOKIE)?.value);
    if (!session) {
      redirect("/login");
    }
    userEmail = session.email;
  }

  const data = loadDashboardData();
  const staging = loadStagingItems();

  return (
    <DashboardShell
      initialData={data}
      initialStaging={staging}
      localMode={localMode}
      userEmail={userEmail}
    />
  );
}
