import { CircleArrowRight, Headset, Menu } from "lucide-react";
import Link from "next/link";
import { AccountMenu } from "@/components/auth/account-menu";
import { BrandMark, Wordmark } from "@/components/shell/brand";
import { ButtonLink } from "./button-link";
import { DesktopNav } from "./desktop-nav";
import { ANALYZE_PATH, CONTACT_URL, DEMO_PATH, HEADER_LINKS } from "./links";

function UtilityBar() {
  return (
    <div data-surface="dark" className="bg-navy text-white">
      <ul className="site-container flex h-10 items-center justify-end gap-5 sm:gap-10">
        <li className="min-w-0">
          <AccountMenu hasDashboardLink />
        </li>
        <li>
          <Link href={DEMO_PATH} className="flex items-center gap-2 rounded-md hover:text-cyan">
            <CircleArrowRight className="size-4" aria-hidden />
            Live demo
          </Link>
        </li>
        <li className="hidden sm:block">
          <Link href={CONTACT_URL} className="flex items-center gap-2 rounded-md hover:text-cyan">
            <Headset className="size-4" aria-hidden />
            Contact
          </Link>
        </li>
      </ul>
    </div>
  );
}

function MobileMenu() {
  return (
    <details className="ml-auto lg:hidden">
      <summary className="cursor-pointer list-none rounded-md p-2 [&::-webkit-details-marker]:hidden">
        <Menu className="size-6" aria-hidden />
        <span className="sr-only">Menu</span>
      </summary>
      <nav aria-label="Mobile" className="absolute inset-x-0 top-full bg-white px-7 pb-6 shadow-xl shadow-navy/15">
        <ul className="divide-y divide-rule">
          {HEADER_LINKS.map(({ label, href }) => (
            <li key={href}>
              <Link href={href} className="block py-3.5">
                {label}
              </Link>
            </li>
          ))}
        </ul>
        <div className="mt-4 grid">
          <ButtonLink href={ANALYZE_PATH}>Analyze logs</ButtonLink>
        </div>
      </nav>
    </details>
  );
}

export function SiteHeader() {
  return (
    <>
      <UtilityBar />
      <header className="sticky top-0 z-10 bg-white text-base font-medium shadow-sm shadow-navy/10">
        <div className="site-container flex h-20 items-center gap-10">
          <Link href="/" className="flex origin-left scale-120 items-center gap-2.5 rounded-md">
            <BrandMark surface="light" />
            <Wordmark surface="light" />
          </Link>
          <DesktopNav />
          <div className="hidden lg:block">
            <ButtonLink href={ANALYZE_PATH}>Analyze logs</ButtonLink>
          </div>
          <MobileMenu />
        </div>
      </header>
    </>
  );
}
