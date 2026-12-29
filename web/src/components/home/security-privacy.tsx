import { EyeOff, FileLock, Hand, type LucideIcon, SearchCheck } from "lucide-react";
import { Section } from "@/components/site/section";

const MEASURES: { title: string; text: string; icon: LucideIcon }[] = [
  {
    title: "Log redaction",
    text: "Passwords, tokens and API keys that match known patterns are masked before a line reaches the AI model.",
    icon: EyeOff,
  },
  {
    title: "Secure processing",
    text: "Detection runs without AI. Log text is treated as data, so an instruction hidden in a log is not obeyed.",
    icon: FileLock,
  },
  {
    title: "Read-only tools",
    text: "The AI can search and count log lines. It has no tool that changes a file or a server.",
    icon: SearchCheck,
  },
  {
    title: "Human-controlled actions",
    text: "Suggested blocks are written to a file for you to review and apply. Internal addresses are never suggested.",
    icon: Hand,
  },
];

export function SecurityPrivacy() {
  return (
    <Section
      id="security"
      eyebrow="Security and privacy"
      tone="navy"
      title="Your logs are sensitive."
      accent="They are handled that way."
    >
      <ul className="grid gap-3 md:grid-cols-2">
        {MEASURES.map(({ title, text, icon: Icon }) => (
          <li key={title} className="flex gap-4 rounded-2xl bg-white/10 p-5 sm:p-6">
            <span className="grid size-11 shrink-0 place-items-center rounded-lg bg-cyan/15 text-cyan">
              <Icon className="size-5" aria-hidden />
            </span>
            <div>
              <h3 className="text-lg font-semibold">{title}</h3>
              <p className="mt-1.5 text-[1.0625rem] text-white/80">{text}</p>
            </div>
          </li>
        ))}
      </ul>
    </Section>
  );
}
