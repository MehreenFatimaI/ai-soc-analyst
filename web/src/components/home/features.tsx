import { Section } from "@/components/site/section";
import { ApprovalExample, ChatExample, CorrelationExample, DetectionExample, StagesExample } from "./feature-examples";

const TONES = {
  navy: { tile: "bg-navy text-white", text: "text-white/80" },
  mist: { tile: "bg-linear-to-br from-mist to-sky", text: "text-slate" },
  white: { tile: "border border-rule bg-white", text: "text-slate" },
};

const FEATURES = [
  {
    title: "Threat detection",
    text: "Eleven fixed rules check every line. The same log always gives the same result.",
    example: DetectionExample,
    tone: TONES.navy,
    className: "lg:col-span-7",
  },
  {
    title: "Incident correlation",
    text: "Alerts from the same address or account become one incident, so you review one story.",
    example: CorrelationExample,
    tone: TONES.mist,
    className: "lg:col-span-5",
  },
  {
    title: "MITRE mapping",
    text: "Attack stages are listed in order, each with its technique number.",
    example: StagesExample,
    tone: TONES.white,
    className: "lg:col-span-4",
  },
  {
    title: "AI chat",
    text: "Ask in plain language. Answers cite the lines they came from.",
    example: ChatExample,
    tone: TONES.mist,
    className: "lg:col-span-4",
  },
  {
    title: "Response review",
    text: "Get the rule that blocks an attacker, then approve or reject it.",
    example: ApprovalExample,
    tone: TONES.white,
    className: "lg:col-span-4",
  },
];

export function Features() {
  return (
    <Section
      id="features"
      eyebrow="Core features"
      align="center"
      title="Everything between the log file"
      accent="and the decision"
    >
      <ul className="grid gap-5 lg:grid-cols-12">
        {FEATURES.map(({ title, text, example: Example, tone, className }) => (
          <li key={title} className={`flex min-w-0 flex-col rounded-3xl p-6 sm:p-8 ${tone.tile} ${className}`}>
            <h3 className="text-2xl font-bold">{title}</h3>
            <p className={`mt-2 max-w-md text-[1.0625rem] ${tone.text}`}>{text}</p>
            <div className="mt-auto pt-8" aria-hidden>
              <Example />
            </div>
          </li>
        ))}
      </ul>
    </Section>
  );
}
