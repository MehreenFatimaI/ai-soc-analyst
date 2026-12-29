import { Plus } from "lucide-react";
import { ButtonLink } from "@/components/site/button-link";
import { Eyebrow } from "@/components/site/eyebrow";
import { ANALYZE_PATH } from "@/components/site/links";
import { Section } from "@/components/site/section";

const QUESTIONS = [
  {
    question: "Which logs can it read?",
    answer:
      "Nginx and Apache access logs, and Linux authentication logs. Windows and firewall logs are not supported yet.",
  },
  {
    question: "Can I upload my own log on this website?",
    answer:
      "Yes, a .log or .txt file of up to 4 MB. It is saved only if you are logged in, so you can open it again, and you can delete it at any time. The live demo works without a file.",
  },
  {
    question: "Does it work without AI?",
    answer: "Yes. Detection, incidents and severity come from fixed rules. AI adds the explanation and the chat.",
  },
  {
    question: "Will it block an attacker for me?",
    answer: "No. It prepares the firewall rule. You approve it and apply it yourself.",
  },
  {
    question: "Does a clean result mean my server is safe?",
    answer:
      "No. It means the 11 rules found nothing in the lines you gave it. An attack outside those rules can be missed.",
  },
];

export function Faq() {
  return (
    <>
      <Section id="faq" eyebrow="Questions and answers" title="Common questions">
        <div className="divide-y divide-rule border-y border-rule">
          {QUESTIONS.map(({ question, answer }) => (
            <details key={question} name="faq" className="group">
              <summary className="flex cursor-pointer list-none items-center justify-between gap-4 py-5 text-xl font-semibold transition-colors group-open:text-ocean hover:text-ocean [&::-webkit-details-marker]:hidden">
                {question}
                <Plus className="size-5 shrink-0 text-ocean transition-transform group-open:rotate-45" aria-hidden />
              </summary>
              <p className="max-w-3xl pb-6 text-lg text-slate">{answer}</p>
            </details>
          ))}
        </div>
      </Section>
      <section
        aria-labelledby="start-title"
        className="mx-2 mb-6 rounded-4xl bg-linear-to-br from-mist to-sky px-6 py-20 text-center sm:mx-6 md:py-28"
      >
        <Eyebrow>Get started</Eyebrow>
        <h2 id="start-title" className="text-3xl font-bold tracking-tight text-balance md:text-4xl">
          See what a log <span className="text-ocean">is telling you</span>
        </h2>
        <p className="mx-auto mt-4 mb-8 max-w-xl text-lg text-slate">
          Upload an access log or an auth.log and get its incidents in one view. No account needed.
        </p>
        <ButtonLink href={ANALYZE_PATH}>Start analyzing</ButtonLink>
      </section>
    </>
  );
}
