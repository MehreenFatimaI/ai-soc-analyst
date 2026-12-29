"use client";

import { ListChecks, type LucideIcon, MessageCircleQuestion, Save } from "lucide-react";
import { ButtonLink } from "@/components/site/button-link";
import { useUser } from "@/lib/auth";

const BENEFITS: { title: string; text: string; icon: LucideIcon; isPlanned?: boolean }[] = [
  { title: "Keep your results", text: "Open any log you checked before from your history.", icon: Save },
  {
    title: "Ask the AI analyst",
    text: "Ask what an alert means and what to do next.",
    icon: MessageCircleQuestion,
    isPlanned: true,
  },
  {
    title: "Track your work",
    text: "Mark which steps are done and which are left.",
    icon: ListChecks,
    isPlanned: true,
  },
];

export function LoginNotice() {
  const user = useUser();
  if (user) return null;

  return (
    <aside
      aria-labelledby="login-title"
      className="mt-14 grid overflow-hidden rounded-3xl border border-rule bg-white lg:grid-cols-[1fr_1.2fr]"
    >
      <div className="flex flex-col items-start justify-center bg-mist p-6 sm:p-10">
        <h3 id="login-title" className="text-2xl font-bold text-balance md:text-3xl">
          To get help from us, please log in
        </h3>
        <p className="mt-3 mb-6 text-slate">
          This result is not saved and disappears when you leave the page. Logs you check while logged in are kept in
          your history.
        </p>
        <ButtonLink href="/login">Log in</ButtonLink>
      </div>
      <ul className="divide-y divide-rule px-6 sm:px-10">
        {BENEFITS.map(({ title, text, icon: Icon, isPlanned }) => (
          <li key={title} className="flex items-center gap-4 py-5">
            <span className="grid size-11 shrink-0 place-items-center rounded-xl bg-sky text-ocean">
              <Icon className="size-5" aria-hidden />
            </span>
            <div>
              <h4 className="font-semibold">
                {title}
                {isPlanned && <span className="ml-2 rounded-full bg-sky px-2.5 py-0.5 text-sm font-normal">Soon</span>}
              </h4>
              <p className="text-base text-slate">{text}</p>
            </div>
          </li>
        ))}
      </ul>
    </aside>
  );
}
