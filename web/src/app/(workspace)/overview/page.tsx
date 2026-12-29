import type { Metadata } from "next";
import { OverviewDashboard } from "@/components/overview/overview-dashboard";
import { getOverview } from "@/lib/overview";

export const metadata: Metadata = { title: "Live demo" };

export default function OverviewPage() {
  const overview = getOverview();
  const day = overview.period ? `, ${overview.period.start.slice(0, 10)}` : "";

  return (
    <OverviewDashboard
      overview={overview}
      title="Security overview"
      description={`Synthetic demo data from ${overview.file_name}${day}`}
    />
  );
}
