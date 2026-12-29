import { FileCheck, Gauge, type LucideIcon, UserCheck, WifiOff } from "lucide-react";
import { Section } from "@/components/site/section";

const POINTS: { title: string; text: string; icon: LucideIcon }[] = [
  {
    title: "Evidence before opinion",
    text: "Rules find the attack first. The AI only explains what they found, and its references must come from the project's own security library.",
    icon: FileCheck,
  },
  {
    title: "Risk you can explain",
    text: "An incident is critical when it holds a high-severity alert and spans three or more attack stages. There is no hidden score.",
    icon: Gauge,
  },
  {
    title: "IP checks that stay offline",
    text: "Addresses are compared with blocklists stored next to the tool. No address is sent to a lookup service.",
    icon: WifiOff,
  },
  {
    title: "A person has the last word",
    text: "The AI cannot close a serious incident as a false alarm, and it cannot apply a block.",
    icon: UserCheck,
  },
];

export function SellingPoints() {
  return (
    <Section id="why" eyebrow="Why TraceWard" tone="mist" align="center" title="Why you can" accent="trust the answer">
      <ul className="grid gap-5 md:grid-cols-2">
        {POINTS.map(({ title, text, icon: Icon }) => (
          <li
            key={title}
            className="group flex flex-col gap-5 rounded-3xl bg-white p-6 shadow-lg shadow-navy/5 sm:flex-row sm:p-8"
          >
            <span className="grid size-16 shrink-0 place-items-center rounded-2xl bg-navy text-cyan transition-colors group-hover:bg-ocean group-hover:text-white">
              <Icon className="size-8" strokeWidth={1.6} aria-hidden />
            </span>
            <div>
              <h3 className="text-xl font-semibold">{title}</h3>
              <p className="mt-2 text-[1.0625rem] text-slate">{text}</p>
            </div>
          </li>
        ))}
      </ul>
    </Section>
  );
}
