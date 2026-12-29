import { Menu } from "lucide-react";
import { Suspense } from "react";
import { AccountMenu } from "@/components/auth/account-menu";
import { BrandMark, Wordmark } from "./brand";
import { NavigationList } from "./navigation-list";

export function MobileHeader() {
  return (
    <details data-surface="dark" className="bg-navy text-base text-white lg:hidden print:hidden">
      <summary className="flex cursor-pointer list-none items-center gap-3 p-4 [&::-webkit-details-marker]:hidden">
        <BrandMark />
        <Wordmark />
        <Menu className="ml-auto size-6" aria-hidden />
        <span className="sr-only">Menu</span>
      </summary>
      <nav aria-label="Workspace" className="px-3 pb-3">
        <Suspense>
          <NavigationList />
        </Suspense>
      </nav>
      <div className="border-t border-white/15 px-6 py-4">
        <AccountMenu />
      </div>
    </details>
  );
}
