"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { NAVIGATION, PLANNED } from "./navigation";

const ITEM = "flex h-11 items-center gap-3 rounded-lg px-3";

export function NavigationList() {
  const pathname = usePathname();

  return (
    <>
      <ul className="space-y-1">
        {NAVIGATION.map(({ label, icon: Icon, href }) => (
          <li key={label}>
            <Link
              href={href}
              aria-current={pathname === href || pathname.startsWith(`${href}/`) ? "page" : undefined}
              className={`${ITEM} text-white/80 transition-colors hover:bg-white/10 aria-[current]:bg-white/10 aria-[current]:font-semibold aria-[current]:text-white`}
            >
              <Icon className="size-5 shrink-0" aria-hidden />
              {label}
            </Link>
          </li>
        ))}
      </ul>
      <h2 className="mt-8 mb-1 px-3 text-sm font-semibold text-white">Coming soon</h2>
      <ul>
        {PLANNED.map(({ label, icon: Icon }) => (
          <li key={label} className={`${ITEM} text-white/65`}>
            <Icon className="size-5 shrink-0" aria-hidden />
            {label}
          </li>
        ))}
      </ul>
    </>
  );
}
