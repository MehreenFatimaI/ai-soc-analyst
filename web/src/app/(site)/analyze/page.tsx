import type { Metadata } from "next";
import { LogAnalyzer } from "@/components/analyze/log-analyzer";
import { PageHero } from "@/components/site/page-hero";

export const metadata: Metadata = { title: "Analyze logs" };

export default function AnalyzePage() {
  return (
    <>
      <PageHero eyebrow="Analyze logs" title="See what your log is telling you" className="pb-36 md:pb-40">
        <p className="mx-auto mt-4 max-w-2xl text-lg text-white/90 md:text-xl">
          Upload an Nginx or Apache access log, or a Linux auth.log. It is checked in memory and not saved.
        </p>
      </PageHero>
      <LogAnalyzer />
    </>
  );
}
