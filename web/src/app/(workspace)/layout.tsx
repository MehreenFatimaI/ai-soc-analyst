import { MobileHeader } from "@/components/shell/mobile-header";
import { Sidebar } from "@/components/shell/sidebar";

export default function WorkspaceLayout({ children }: { children: React.ReactNode }) {
  return (
    <div data-surface="light" className="min-h-dvh bg-white lg:flex">
      <Sidebar />
      <MobileHeader />
      <main className="light-data min-w-0 flex-1 px-5 py-8 text-base text-ink lg:px-10 lg:py-10 print:p-0">{children}</main>
    </div>
  );
}
