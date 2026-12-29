import type { Metadata } from "next";
import { MemberDashboard } from "@/components/history/member-dashboard";
import { MemberPage } from "@/components/history/member-page";

export const metadata: Metadata = { title: "Dashboard" };

export default function DashboardPage() {
  return (
    <MemberPage title="Log in to see your dashboard">
      <MemberDashboard />
    </MemberPage>
  );
}
