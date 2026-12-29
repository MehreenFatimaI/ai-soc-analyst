import { FileText, Lock, type LucideIcon, MessageCircleQuestion, Quote } from "lucide-react";
import { BrandMark } from "@/components/shell/brand";
import { Eyebrow } from "@/components/site/eyebrow";

const POINTS: { title: string; text: string; icon: LucideIcon }[] = [
  { title: "Plain questions", text: "Ask the way you would ask a colleague.", icon: MessageCircleQuestion },
  { title: "Cited lines", text: "Every answer names the log lines it used.", icon: Quote },
  { title: "Read-only", text: "It can search the log, never change it.", icon: Lock },
];

const EVIDENCE = [
  { lines: "26-33", text: "Failed password for ali from 198.51.100.23" },
  { lines: "34", text: "Accepted password for ali from 198.51.100.23" },
  { lines: "36-37", text: "useradd support, then usermod -aG sudo support" },
];

function Question({ children }: { children: React.ReactNode }) {
  return (
    <p className="ml-auto w-fit max-w-[85%] rounded-2xl rounded-br-sm bg-ocean px-5 py-3 text-[1.0625rem] text-white">
      {children}
    </p>
  );
}

function Answer({ children }: { children: React.ReactNode }) {
  return (
    <div className="flex items-start gap-3">
      <span className="hidden size-10 shrink-0 place-items-center rounded-full bg-navy sm:grid">
        <span className="scale-75">
          <BrandMark />
        </span>
      </span>
      <div className="min-w-0 rounded-2xl rounded-tl-sm bg-mist px-5 py-4 text-[1.0625rem]">{children}</div>
    </div>
  );
}

function Evidence() {
  return (
    <ul className="mt-4 divide-y divide-rule overflow-hidden rounded-xl bg-white">
      {EVIDENCE.map(({ lines, text }) => (
        <li key={lines} className="flex items-start gap-3 px-3 py-2.5 font-mono text-xs leading-5">
          <span className="w-14 shrink-0 rounded-md bg-sky text-center font-medium">{lines}</span>
          <span className="min-w-0 break-words text-slate">{text}</span>
        </li>
      ))}
    </ul>
  );
}

function Conversation() {
  return (
    <figure>
      <div
        data-surface="light"
        className="overflow-hidden rounded-3xl bg-white text-navy shadow-2xl shadow-navy-deep/50"
      >
        <p className="flex items-center gap-2 border-b border-rule px-5 py-4 font-medium sm:px-6">
          <FileText className="size-4 text-ocean" aria-hidden />
          attack_scenario.log
          <span className="ml-auto rounded-full bg-sky px-3 py-1 text-xs">Example</span>
        </p>
        <div className="space-y-5 p-5 sm:p-6">
          <Question>Was any account taken over?</Question>
          <Answer>
            <p>
              Yes, most likely <strong>ali</strong>. Eight logins failed within seconds, then one succeeded from the
              same address. That session opened a root shell and created an admin account called{" "}
              <strong>support</strong>.
            </p>
            <Evidence />
          </Answer>
          <Question>What should I do first?</Question>
          <Answer>
            <p>
              Lock <strong>ali</strong> and <strong>support</strong>, then block 198.51.100.23. Each step needs your
              approval.
            </p>
          </Answer>
        </div>
      </div>
      <figcaption className="mt-4 text-white/80">
        Written from the sample log to show the format. AI chat is not on this website yet.
      </figcaption>
    </figure>
  );
}

export function AnalystPreview() {
  return (
    <section
      id="analyst"
      aria-labelledby="analyst-title"
      data-surface="dark"
      className="mx-2 my-20 scroll-mt-20 rounded-4xl bg-linear-to-br from-navy-deep to-navy-bright px-5 py-20 text-white sm:mx-6 sm:px-10 md:my-28 md:py-28"
    >
      <div className="mx-auto grid max-w-7xl items-center gap-12 lg:grid-cols-[1fr_1.35fr] lg:gap-16">
        <div>
          <Eyebrow>AI analyst</Eyebrow>
          <h2 id="analyst-title" className="text-3xl font-bold tracking-tight md:text-4xl">
            Ask the log <span className="text-cyan">a question</span>
          </h2>
          <ul className="mt-10 space-y-7">
            {POINTS.map(({ title, text, icon: Icon }) => (
              <li key={title} className="flex gap-4">
                <span className="grid size-12 shrink-0 place-items-center rounded-xl bg-white/10 text-cyan">
                  <Icon className="size-6" aria-hidden />
                </span>
                <div>
                  <h3 className="text-lg font-semibold">{title}</h3>
                  <p className="mt-0.5 text-[1.0625rem] text-white/80">{text}</p>
                </div>
              </li>
            ))}
          </ul>
        </div>
        <Conversation />
      </div>
    </section>
  );
}
