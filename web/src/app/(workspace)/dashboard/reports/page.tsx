import type { Metadata } from "next";
import { MemberPage } from "@/components/history/member-page";
import { Reports } from "@/components/reports/reports";

export const metadata: Metadata = { title: "Reports" };

export default function ReportsPage() {
  return (
    <MemberPage title="Log in to see your reports">
      <Reports />
    </MemberPage>
  );
}
