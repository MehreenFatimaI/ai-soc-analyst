import { ChartSpline, ListOrdered, type LucideIcon, Network } from "lucide-react";
import Image from "next/image";
import { ButtonLink } from "@/components/site/button-link";
import { Eyebrow } from "@/components/site/eyebrow";
import { DEMO_PATH } from "@/components/site/links";
import preview from "../../../public/laptop-phone.webp";

const POINTS: { title: string; text: string; icon: LucideIcon }[] = [
  { title: "Incident map", text: "See which address reached which account, and how.", icon: Network },
  { title: "Alerts", text: "Open any alert to see the proof and what to do.", icon: ListOrdered },
  { title: "Log activity", text: "Spot the minutes when suspicious lines pile up.", icon: ChartSpline },
];

export function DashboardPreview() {
  return (
    <section id="dashboard" aria-labelledby="dashboard-title" className="site-container scroll-mt-20 py-20 md:py-28">
      <div className="grid items-center gap-12 lg:grid-cols-[1fr_1.45fr] lg:gap-16">
        <div>
          <Eyebrow>Live dashboard</Eyebrow>
          <h2 id="dashboard-title" className="text-3xl font-bold tracking-tight text-balance md:text-4xl">
            The whole attack <span className="text-ocean">on one screen</span>
          </h2>
          <p className="mt-5 text-lg text-slate">
            Pick an incident and its map and alerts follow. The most severe one is already open.
          </p>
          <ul className="mt-8 space-y-6">
            {POINTS.map(({ title, text, icon: Icon }) => (
              <li key={title} className="flex gap-4">
                <span className="grid size-12 shrink-0 place-items-center rounded-xl bg-sky text-ocean">
                  <Icon className="size-6" aria-hidden />
                </span>
                <div>
                  <h3 className="text-lg font-semibold">{title}</h3>
                  <p className="text-[1.0625rem] text-slate">{text}</p>
                </div>
              </li>
            ))}
          </ul>
          <div className="mt-9">
            <ButtonLink href={DEMO_PATH}>Try live demo</ButtonLink>
          </div>
        </div>
        <Image
          src={preview}
          alt="A laptop and a phone showing the incident map, timeline and log activity of a sample log"
          sizes="(min-width: 1024px) 55vw, 100vw"
        />
      </div>
    </section>
  );
}
