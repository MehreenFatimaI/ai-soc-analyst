import { Menu } from "lucide-react";
import { BrandMark, Wordmark } from "./brand";
import { NavigationList } from "./navigation-list";

export function MobileHeader() {
  return (
    <details className="border-b border-line bg-panel md:hidden">
      <summary className="flex cursor-pointer list-none items-center gap-3 p-4 [&::-webkit-details-marker]:hidden">
        <BrandMark />
        <Wordmark />
        <Menu className="ml-auto size-5 text-muted" aria-hidden />
        <span className="sr-only">Menu</span>
      </summary>
      <nav aria-label="Workspace" className="px-3 pb-3">
        <NavigationList />
      </nav>
    </details>
  );
}
