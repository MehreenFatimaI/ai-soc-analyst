"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { NAVIGATION } from "./navigation";

const ITEM = "flex h-10 items-center gap-3 rounded-lg px-3 whitespace-nowrap";

export function NavigationList({ compact = false }: { compact?: boolean }) {
  const pathname = usePathname();
  const labelClass = compact ? "sr-only 2xl:not-sr-only 2xl:whitespace-nowrap" : "";

  return (
    <ul className="space-y-1">
      {NAVIGATION.map(({ label, icon: Icon, href }) => {
        const content = (
          <>
            <Icon className="size-4.5 shrink-0" aria-hidden />
            <span className={labelClass}>{label}</span>
          </>
        );
        if (!href) {
          return (
            <li key={label} title={`${label}: not built yet`} className={`${ITEM} text-muted/60`}>
              {content}
              <span className={`${labelClass} 2xl:ml-auto text-xs`}>Soon</span>
            </li>
          );
        }
        const isCurrent = pathname === href;
        return (
          <li key={label}>
            <Link
              href={href}
              title={label}
              aria-current={isCurrent ? "page" : undefined}
              className={`${ITEM} ${isCurrent ? "bg-cyan/15 text-cyan" : "text-muted hover:bg-raised"}`}
            >
              {content}
            </Link>
          </li>
        );
      })}
    </ul>
  );
}
