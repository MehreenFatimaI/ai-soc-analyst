import type { Metadata } from "next";
import { OverviewDashboard } from "@/components/overview/overview-dashboard";
import { getOverview } from "@/lib/overview";

export const metadata: Metadata = { title: "Security overview" };

export default function OverviewPage() {
  return <OverviewDashboard overview={getOverview()} />;
}
