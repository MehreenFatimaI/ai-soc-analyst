import type { Incident } from "@/lib/overview";
import { Section } from "@/components/site/section";
import { HeroPreview } from "./hero-preview";

const SOURCES = [
  { name: "Nginx", file: "access.log", finds: "SQL injection, path traversal, scanning tools and file probes." },
  { name: "Apache", file: "access.log", finds: "The same web attacks, from the common and combined formats." },
  { name: "Linux authentication", file: "auth.log", finds: "Brute-force logins, stolen accounts and new admin users." },
];

export function LogSources({ incident }: { incident: Incident }) {
  return (
    <Section
      id="log-sources"
      eyebrow="Supported logs"
      title="Works with the logs"
      accent="you already have"
      intro="No agent to install. Mixed files are fine too: each line is recognised on its own."
    >
      <div className="mb-16">
        <HeroPreview incident={incident} />
      </div>
      <dl className="grid gap-8 md:grid-cols-3 md:gap-0 md:divide-x md:divide-rule">
        {SOURCES.map(({ name, file, finds }) => (
          <div key={name} className="md:px-8 md:first:pl-0 md:last:pr-0">
            <dt>
              <span className="block text-2xl font-semibold">{name}</span>
              <span className="mt-1 block font-mono text-ocean">{file}</span>
            </dt>
            <dd className="mt-3 text-[1.0625rem] text-slate">{finds}</dd>
          </div>
        ))}
      </dl>
    </Section>
  );
}
