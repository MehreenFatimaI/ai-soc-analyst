"use client";

import { ListChecks, type LucideIcon, MessageCircleQuestion, Save } from "lucide-react";
import { ButtonLink } from "@/components/site/button-link";
import { useUser } from "@/lib/auth";

const PLANNED: { title: string; text: string; icon: LucideIcon }[] = [
  { title: "Ask the AI analyst", text: "Ask what an alert means and what to do next.", icon: MessageCircleQuestion },
  { title: "Keep your results", text: "Come back to a log you checked before.", icon: Save },
  { title: "Track your work", text: "Mark which steps are done and which are left.", icon: ListChecks },
];

export function LoginNotice() {
  const user = useUser();

  return (
    <aside
      aria-labelledby="login-title"
      className="mt-14 grid overflow-hidden rounded-3xl border border-rule bg-white lg:grid-cols-[1fr_1.2fr]"
    >
      <div className="flex flex-col items-start justify-center bg-mist p-6 sm:p-10">
        <h3 id="login-title" className="text-2xl font-bold text-balance md:text-3xl">
          {user ? "You are logged in" : "To get help from us, please log in"}
        </h3>
        <p className="mt-3 text-slate">
          Results are not saved yet, so this one disappears when you leave or reload the page.
        </p>
        {!user && (
          <div className="mt-6">
            <ButtonLink href="/login">Log in</ButtonLink>
          </div>
        )}
      </div>
      <div className="px-6 pt-6 sm:px-10">
        <p className="font-semibold text-ocean">Coming soon for logged-in users</p>
        <ul className="divide-y divide-rule">
          {PLANNED.map(({ title, text, icon: Icon }) => (
            <li key={title} className="flex items-center gap-4 py-5">
              <span className="grid size-11 shrink-0 place-items-center rounded-xl bg-sky text-ocean">
                <Icon className="size-5" aria-hidden />
              </span>
              <div>
                <h4 className="font-semibold">{title}</h4>
                <p className="text-base text-slate">{text}</p>
              </div>
            </li>
          ))}
        </ul>
      </div>
    </aside>
  );
}
