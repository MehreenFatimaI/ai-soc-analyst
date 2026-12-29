"use client";

import { ChevronDown } from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import { HEADER_LINKS, type HeaderLink } from "./links";

function useVisibleSection(pathname: string) {
  const [section, setSection] = useState<string>();

  useEffect(() => {
    const observer = new IntersectionObserver(
      (entries) => {
        for (const { target, isIntersecting } of entries) {
          setSection((current) => {
            if (isIntersecting) return target.id;
            return current === target.id ? undefined : current;
          });
        }
      },
      { rootMargin: "-40% 0px -59% 0px" },
    );
    const ids = HEADER_LINKS.flatMap(({ sections }) => sections ?? []);
    ids.forEach((id) => {
      const element = document.getElementById(id);
      if (element) observer.observe(element);
    });
    return () => {
      observer.disconnect();
      setSection(undefined);
    };
  }, [pathname]);

  return section;
}

function NavItem({ label, href, menu, isActive }: HeaderLink & { isActive: boolean }) {
  return (
    <li className="group relative flex h-20 items-center">
      <Link
        href={href}
        aria-current={isActive ? "true" : undefined}
        className="flex items-center gap-1.5 rounded-md px-3 py-2 whitespace-nowrap transition-colors hover:text-ocean aria-[current]:text-ocean"
      >
        {label}
        {menu && <ChevronDown className="size-4 text-ocean transition-transform group-hover:rotate-180" aria-hidden />}
      </Link>
      {menu && (
        <ul className="invisible absolute top-full left-0 w-56 rounded-b-xl bg-white p-2 opacity-0 shadow-xl shadow-navy/15 transition-opacity group-focus-within:visible group-focus-within:opacity-100 group-hover:visible group-hover:opacity-100">
          {menu.map((item) => (
            <li key={item.label}>
              <Link href={item.href} className="block rounded-lg px-3 py-2.5 hover:bg-mist">
                {item.label}
              </Link>
            </li>
          ))}
        </ul>
      )}
    </li>
  );
}

export function DesktopNav() {
  const pathname = usePathname();
  const section = useVisibleSection(pathname);

  return (
    <nav aria-label="Main" className="ml-auto hidden lg:block">
      <ul className="flex gap-2 xl:gap-5">
        {HEADER_LINKS.map((link) => (
          <NavItem
            key={link.href}
            {...link}
            isActive={link.href === pathname || Boolean(section && link.sections?.includes(section))}
          />
        ))}
      </ul>
    </nav>
  );
}
