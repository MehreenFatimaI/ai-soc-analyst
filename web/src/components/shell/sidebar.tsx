import Link from "next/link";
import { Suspense } from "react";
import { AccountMenu } from "@/components/auth/account-menu";
import { BrandMark, Wordmark } from "./brand";
import { NavigationList } from "./navigation-list";

export function Sidebar() {
  return (
    <aside
      data-surface="dark"
      className="sticky top-0 hidden h-dvh w-64 shrink-0 flex-col overflow-y-auto bg-navy px-4 py-6 text-base text-white lg:flex print:hidden"
    >
      <Link href="/" className="mb-8 flex items-center gap-3 rounded-lg px-3">
        <BrandMark />
        <Wordmark />
      </Link>
      <nav aria-label="Workspace">
        <Suspense>
          <NavigationList />
        </Suspense>
      </nav>
      <div className="mt-auto border-t border-white/15 px-3 pt-5">
        <AccountMenu />
      </div>
    </aside>
  );
}
