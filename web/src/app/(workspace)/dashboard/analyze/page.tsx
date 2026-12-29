import type { Metadata } from "next";
import { DashboardAnalyzer } from "@/components/history/dashboard-analyzer";
import { MemberPage } from "@/components/history/member-page";

export const metadata: Metadata = { title: "Analyze a log" };

export default function DashboardAnalyzePage() {
  return (
    <MemberPage title="Log in to analyze a log here">
      <DashboardAnalyzer />
    </MemberPage>
  );
}
