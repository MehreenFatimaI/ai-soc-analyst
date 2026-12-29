import type { Metadata } from "next";
import { HistoryList } from "@/components/history/history-list";
import { MemberPage } from "@/components/history/member-page";

export const metadata: Metadata = { title: "History" };

export default function HistoryPage() {
  return (
    <MemberPage>
      <HistoryList />
    </MemberPage>
  );
}
