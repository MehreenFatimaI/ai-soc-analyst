import { BrandMark, Wordmark } from "./brand";
import { NavigationList } from "./navigation-list";

export function Sidebar() {
  return (
    <aside className="sticky top-0 hidden h-dvh w-17 shrink-0 flex-col gap-6 overflow-y-auto border-r border-line bg-panel/60 p-3 md:flex 2xl:w-60">
      <div className="flex h-10 items-center gap-3 px-2">
        <BrandMark />
        <span className="sr-only 2xl:not-sr-only">
          <Wordmark />
        </span>
      </div>
      <nav aria-label="Workspace">
        <NavigationList compact />
      </nav>
    </aside>
  );
}
