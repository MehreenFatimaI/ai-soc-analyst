import Link from "next/link";

const TONES = {
  navy: "bg-navy text-white hover:bg-ocean",
  white: "bg-white text-navy hover:bg-sky",
  outline: "border border-white/50 text-white hover:bg-white hover:text-navy",
};

interface ButtonLinkProps {
  href: string;
  tone?: keyof typeof TONES;
  children: React.ReactNode;
}

export function ButtonLink({ href, tone = "navy", children }: ButtonLinkProps) {
  return (
    <Link
      href={href}
      className={`inline-flex h-11 items-center justify-center rounded-full px-6 text-base font-semibold whitespace-nowrap transition-colors ${TONES[tone]}`}
    >
      {children}
    </Link>
  );
}
