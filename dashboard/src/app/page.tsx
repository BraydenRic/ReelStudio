import { redirect } from "next/navigation";
import { auth, isLocalMode } from "@/lib/auth";
import { loadDashboardData, loadStagingItems } from "@/lib/data";
import { DashboardShell } from "@/components/DashboardShell";

export const dynamic = "force-dynamic";

export default async function HomePage() {
  const localMode = isLocalMode();
  let userEmail: string | null = null;

  if (!localMode) {
    const session = await auth();
    if (!session?.user?.email) {
      redirect("/login");
    }
    userEmail = session.user.email;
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
