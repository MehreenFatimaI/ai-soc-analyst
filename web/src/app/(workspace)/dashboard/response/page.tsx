import type { Metadata } from "next";
import { MemberPage } from "@/components/history/member-page";
import { ResponseReview } from "@/components/response/response-review";

export const metadata: Metadata = { title: "Response review" };

export default function ResponsePage() {
  return (
    <MemberPage title="Log in to see your suggested actions">
      <ResponseReview />
    </MemberPage>
  );
}
