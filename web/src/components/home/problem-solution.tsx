import { Check, X } from "lucide-react";
import { Eyebrow } from "@/components/site/eyebrow";

const ROWS = [
  { byHand: "Scroll through thousands of lines", withTool: "Every line is checked against 11 rules" },
  { byHand: "Match addresses and times yourself", withTool: "Related alerts become one incident" },
  { byHand: "Look up what a pattern means", withTool: "Each alert names its MITRE technique" },
  { byHand: "Guess what to deal with first", withTool: "The most severe incident is at the top" },
];

const FIGURES = [
  { value: "11", label: "Detection rules" },
  { value: "3", label: "Supported log types" },
  { value: "0", label: "Actions without approval" },
];

function Curve() {
  return (
    <svg viewBox="0 0 2000 290" className="-mb-1 block w-full fill-navy" aria-hidden>
      <path d="M0 290V82C18 48 45 35 80 30C620 -50 1480 80 1940 220C1970 230 1992 255 2000 285V290Z" />
    </svg>
  );
}

export function ProblemSolution() {
  return (
    <section id="problem" aria-labelledby="problem-title" data-surface="dark" className="text-white">
      <Curve />
      <div className="bg-navy">
        <div className="site-container grid gap-14 pt-6 pb-20 md:pb-28 lg:grid-cols-[1.1fr_1fr] lg:items-end">
          <div>
            <Eyebrow>The problem and our solution</Eyebrow>
            <h2 id="problem-title" className="text-3xl font-bold text-balance md:text-4xl">
              The attack is in the log. Finding it is the hard part.
            </h2>
            <div className="mt-5 max-w-xl space-y-3 text-lg text-white/90">
              <p>
                Small teams rarely have someone who reads logs all day, so a break-in can sit in a file for weeks before
                anyone looks.
              </p>
              <p>TraceWard does the reading, joins the clues and leaves the judgement to you.</p>
            </div>
            <dl className="mt-10 grid grid-cols-3 divide-x divide-white/20 border-y border-white/20 py-7">
              {FIGURES.map(({ value, label }) => (
                <div key={label} className="flex flex-col-reverse justify-end px-3 first:pl-0 sm:px-8">
                  <dt className="mt-1 text-[1.0625rem] text-sky">{label}</dt>
                  <dd className="text-4xl font-bold">{value}</dd>
                </div>
              ))}
            </dl>
          </div>
          <div className="overflow-hidden rounded-3xl">
            <div className="bg-white/10 p-6 sm:p-8">
              <h3 className="text-xl font-semibold">Reading logs by hand</h3>
              <ul className="mt-4 space-y-3 text-[1.0625rem] text-white/90">
                {ROWS.map(({ byHand }) => (
                  <li key={byHand} className="flex gap-3">
                    <X className="mt-1 size-4 shrink-0" aria-hidden />
                    {byHand}
                  </li>
                ))}
              </ul>
            </div>
            <div data-surface="light" className="bg-linear-to-br from-mist to-sky p-6 text-navy sm:p-8">
              <h3 className="text-xl font-semibold">With TraceWard AI</h3>
              <ul className="mt-4 space-y-3 text-[1.0625rem]">
                {ROWS.map(({ withTool }) => (
                  <li key={withTool} className="flex gap-3">
                    <Check className="mt-1 size-4 shrink-0 text-ocean" aria-hidden />
                    {withTool}
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
