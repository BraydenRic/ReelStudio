import { loadDashboardData, loadStagingItems } from "@/lib/data";
import { DashboardShell } from "@/components/DashboardShell";

export const dynamic = "force-dynamic";

export default function HomePage() {
  const data = loadDashboardData();
  const staging = loadStagingItems();

  return <DashboardShell initialData={data} initialStaging={staging} />;
}
