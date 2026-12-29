import { AnalystPreview } from "@/components/home/analyst-preview";
import { DashboardPreview } from "@/components/home/dashboard-preview";
import { Faq } from "@/components/home/faq";
import { Features } from "@/components/home/features";
import { Hero } from "@/components/home/hero";
import { HowItWorks } from "@/components/home/how-it-works";
import { LogSources } from "@/components/home/log-sources";
import { ProblemSolution } from "@/components/home/problem-solution";
import { SecurityPrivacy } from "@/components/home/security-privacy";
import { SellingPoints } from "@/components/home/selling-points";
import { getOverview } from "@/lib/overview";

export default function HomePage() {
  const overview = getOverview();
  return (
    <>
      <Hero />
      <LogSources incident={overview.incidents[0]} />
      <ProblemSolution />
      <Features />
      <HowItWorks />
      <DashboardPreview />
      <SellingPoints />
      <AnalystPreview />
      <SecurityPrivacy />
      <Faq />
    </>
  );
}
