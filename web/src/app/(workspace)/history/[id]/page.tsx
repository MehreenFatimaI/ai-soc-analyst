import type { Metadata } from "next";
import { Suspense } from "react";
import { MemberPage } from "@/components/history/member-page";
import { SavedAnalysis } from "@/components/history/saved-analysis";

export const metadata: Metadata = { title: "Saved result" };

export default function SavedAnalysisPage({ params }: PageProps<"/history/[id]">) {
  return (
    <MemberPage>
      <Suspense fallback={<p role="status">Loading this file</p>}>
        <SavedAnalysis params={params} />
      </Suspense>
    </MemberPage>
  );
}
