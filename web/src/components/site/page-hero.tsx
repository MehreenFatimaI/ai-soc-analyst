import { Eyebrow } from "./eyebrow";

interface PageHeroProps {
  eyebrow: string;
  title: string;
  className?: string;
  children?: React.ReactNode;
}

export function PageHero({ eyebrow, title, className = "", children }: PageHeroProps) {
  return (
    <header
      data-surface="dark"
      className={`bg-linear-to-r from-navy-bright to-navy-deep px-7 py-20 text-center text-white md:py-28 ${className}`}
    >
      <Eyebrow>{eyebrow}</Eyebrow>
      <h1 className="text-4xl font-bold md:text-5xl">{title}</h1>
      {children}
    </header>
  );
}
