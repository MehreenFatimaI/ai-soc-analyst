import { FileSearch, type LucideIcon, MessageCircleQuestion, ShieldAlert, Upload, UserCheck } from "lucide-react";
import { Section } from "@/components/site/section";

const STEPS: { title: string; text: string; icon: LucideIcon; isPlanned?: boolean }[] = [
  { title: "Upload logs", text: "Add a .log or .txt file from your web server or Linux machine.", icon: Upload },
  { title: "Detect threats", text: "Rules check each line and mark what looks like an attack.", icon: ShieldAlert },
  { title: "Investigate", text: "Open an incident to see its timeline and the evidence lines.", icon: FileSearch },
  {
    title: "Ask the AI",
    text: "Not sure what to do? The AI analyst explains the attack and what to do next.",
    icon: MessageCircleQuestion,
    isPlanned: true,
  },
  {
    title: "Review response",
    text: "Approve or reject each suggested action. Nothing runs by itself.",
    icon: UserCheck,
  },
];

export function HowItWorks() {
  return (
    <Section
      id="how-it-works"
      eyebrow="How it works"
      tone="mist"
      align="center"
      title="Five steps,"
      accent="the last one is yours"
    >
      <ol className="relative grid gap-6 lg:grid-cols-5 lg:grid-rows-[1fr_5rem_1fr] lg:gap-x-4 lg:gap-y-0">
        <li className="absolute inset-x-0 top-1/2 hidden h-0.5 -translate-y-1/2 bg-ocean/30 lg:block" aria-hidden />
        {STEPS.map(({ title, text, icon: Icon, isPlanned }, index) => (
          <li
            key={title}
            className="group grid grid-cols-[3rem_1fr] items-start gap-4 lg:row-span-3 lg:grid-cols-1 lg:grid-rows-subgrid lg:gap-0"
          >
            <span className="relative grid size-12 place-items-center rounded-full bg-ocean text-lg font-bold text-white ring-8 ring-white/70 group-last:bg-navy lg:row-start-2 lg:place-self-center">
              {index + 1}
            </span>
            <div className="rounded-3xl bg-white p-6 shadow-lg shadow-navy/5 lg:group-odd:row-start-3 lg:group-odd:self-start lg:group-even:row-start-1 lg:group-even:self-end">
              <div className="flex items-center justify-between">
                <Icon className="size-7 text-ocean" aria-hidden />
                {isPlanned && <span className="rounded-full bg-sky px-2.5 py-0.5 text-sm">Soon, with login</span>}
              </div>
              <h3 className="mt-4 text-xl font-semibold">{title}</h3>
              <p className="mt-2 text-[1.0625rem] text-slate">{text}</p>
            </div>
          </li>
        ))}
      </ol>
    </Section>
  );
}
