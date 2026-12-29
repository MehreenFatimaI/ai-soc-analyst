import { Eyebrow } from "./eyebrow";

const TONES = {
  plain: { panel: "px-7 sm:px-16", accent: "text-ocean", intro: "text-slate" },
  mist: {
    panel: "mx-2 rounded-4xl px-5 sm:px-10 bg-linear-to-br from-mist to-sky sm:mx-6",
    accent: "text-ocean",
    intro: "text-slate",
  },
  navy: {
    panel: "mx-2 rounded-4xl px-5 sm:px-10 bg-navy text-white sm:mx-6",
    accent: "text-cyan",
    intro: "text-white/80",
  },
};

interface SectionProps {
  id: string;
  eyebrow: string;
  title: string;
  accent?: string;
  intro?: string;
  tone?: keyof typeof TONES;
  align?: "center" | "left";
  children: React.ReactNode;
}

export function Section({ id, eyebrow, title, accent, intro, tone = "plain", align = "left", children }: SectionProps) {
  const { panel, accent: accentColor, intro: introColor } = TONES[tone];
  return (
    <section
      id={id}
      aria-labelledby={`${id}-title`}
      data-surface={tone === "navy" ? "dark" : undefined}
      className={`scroll-mt-20 py-20 md:py-28 ${panel}`}
    >
      <div className="mx-auto max-w-7xl">
        <header className={`mb-10 max-w-3xl md:mb-14 ${align === "center" ? "mx-auto text-center" : ""}`}>
          <Eyebrow>{eyebrow}</Eyebrow>
          <h2 id={`${id}-title`} className="text-3xl font-bold tracking-tight text-balance md:text-4xl">
            {title} {accent && <span className={accentColor}>{accent}</span>}
          </h2>
          {intro && <p className={`mt-5 text-lg text-pretty ${introColor}`}>{intro}</p>}
        </header>
        {children}
      </div>
    </section>
  );
}
