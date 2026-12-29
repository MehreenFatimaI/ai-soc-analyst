import { PageHero } from "./page-hero";

interface ArticleProps {
  eyebrow: string;
  title: string;
  intro: string;
  children: React.ReactNode;
}

export function Article({ eyebrow, title, intro, children }: ArticleProps) {
  return (
    <article>
      <PageHero eyebrow={eyebrow} title={title} />
      <div className="mx-auto max-w-4xl px-7 py-14 text-lg md:py-20 [&_h2]:mt-12 [&_h2]:mb-3 [&_h2]:scroll-mt-28 [&_h2]:text-2xl [&_h2]:font-semibold [&>h2+p]:text-slate">
        <p className="text-xl font-semibold">{intro}</p>
        {children}
      </div>
    </article>
  );
}
