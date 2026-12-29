"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { NAVIGATION } from "./navigation";

export function NavigationList() {
  const pathname = usePathname();
  // The longest match wins, so a page inside the dashboard does not also mark the dashboard.
  const [current] = NAVIGATION.map(({ href }) => href)
    .filter((href) => pathname === href || pathname.startsWith(`${href}/`))
    .sort((a, b) => b.length - a.length);

  return (
    <ul className="space-y-1">
      {NAVIGATION.map(({ label, icon: Icon, href }) => (
        <li key={label}>
          <Link
            href={href}
            aria-current={href === current ? "page" : undefined}
            className="flex h-11 items-center gap-3 rounded-lg px-3 text-white/80 transition-colors hover:bg-white/10 aria-[current]:bg-white/10 aria-[current]:font-semibold aria-[current]:text-white"
          >
            <Icon className="size-5 shrink-0" aria-hidden />
            {label}
          </Link>
        </li>
      ))}
    </ul>
  );
}
