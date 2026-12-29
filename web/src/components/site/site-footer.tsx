import { LockKeyhole, ShieldCheck, UserCheck } from "lucide-react";
import Link from "next/link";
import { BrandMark, Wordmark } from "@/components/shell/brand";
import { ButtonLink } from "./button-link";
import { ANALYZE_PATH, CONTACT_URL, DEMO_PATH, REPOSITORY_URL } from "./links";

const COLUMNS = [
  {
    title: "Product",
    links: [
      { label: "Analyze logs", href: ANALYZE_PATH },
      { label: "Live demo", href: DEMO_PATH },
      { label: "Features", href: "/#features" },
      { label: "How it works", href: "/#how-it-works" },
    ],
  },
  {
    title: "Learn",
    links: [
      { label: "Documentation", href: "/docs" },
      { label: "Log formats", href: "/docs#supported-logs" },
      { label: "Detection rules", href: "/docs#detection-rules" },
      { label: "Common questions", href: "/#faq" },
    ],
  },
  {
    title: "Project",
    links: [
      { label: "Security", href: "/#security" },
      { label: "Privacy policy", href: "/privacy" },
      { label: "GitHub", href: REPOSITORY_URL },
      { label: "Contact", href: CONTACT_URL },
    ],
  },
];

const PROMISES = [
  { text: "Uploaded logs are not saved", icon: LockKeyhole },
  { text: "11 fixed detection rules", icon: ShieldCheck },
  { text: "A person approves every action", icon: UserCheck },
];

export function SiteFooter() {
  return (
    <footer data-surface="dark" className="bg-linear-to-br from-navy-bright to-navy-deep text-base text-white">
      <div className="site-container">
        <div className="flex flex-col gap-6 border-b border-white/15 py-12 md:flex-row md:items-center md:justify-between">
          <div>
            <h2 className="text-2xl font-bold md:text-3xl">Have a log to check?</h2>
            <p className="mt-1 text-lg text-white/80">Upload it and see its incidents. No account needed.</p>
          </div>
          <div className="flex flex-wrap gap-3">
            <ButtonLink href={ANALYZE_PATH} tone="white">
              Analyze logs
            </ButtonLink>
            <ButtonLink href={DEMO_PATH} tone="outline">
              Try live demo
            </ButtonLink>
          </div>
        </div>

        <div className="grid grid-cols-2 gap-x-6 gap-y-10 py-14 md:grid-cols-3 lg:grid-cols-[1.8fr_1fr_1fr_1fr]">
          <div className="col-span-full lg:col-span-1">
            <Link href="/" aria-label="TraceWard AI home" className="inline-flex items-center gap-2.5 rounded-md">
              <BrandMark />
              <Wordmark />
            </Link>
            <p className="mt-4 max-w-xs text-white/80">
              Finds attacks in server logs and explains them in plain language.
            </p>
          </div>
          {COLUMNS.map(({ title, links }) => (
            <nav key={title} aria-label={title}>
              <h2 className="font-semibold text-cyan">{title}</h2>
              <ul className="mt-3 space-y-1">
                {links.map(({ label, href }) => (
                  <li key={label}>
                    <Link
                      href={href}
                      className="inline-block rounded-md py-1 text-white/80 underline-offset-4 transition-colors hover:text-white hover:underline"
                    >
                      {label}
                    </Link>
                  </li>
                ))}
              </ul>
            </nav>
          ))}
        </div>

        <ul className="flex flex-col gap-3 border-t border-white/15 py-7 text-white/80 md:flex-row md:justify-between">
          {PROMISES.map(({ text, icon: Icon }) => (
            <li key={text} className="flex items-center gap-2.5">
              <Icon className="size-5 shrink-0 text-cyan" aria-hidden />
              {text}
            </li>
          ))}
        </ul>
      </div>
    </footer>
  );
}
