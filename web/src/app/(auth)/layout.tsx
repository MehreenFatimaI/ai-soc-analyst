import Image from "next/image";
import Link from "next/link";
import { BrandMark, Wordmark } from "@/components/shell/brand";
import background from "../../../public/login-background.webp";

export default function AuthLayout({ children }: { children: React.ReactNode }) {
  return (
    <div data-surface="dark" className="relative isolate flex min-h-dvh flex-col bg-midnight text-base text-white">
      <Image src={background} alt="" fill preload sizes="100vw" className="-z-10 object-cover object-left" />
      <div className="absolute inset-0 -z-10 bg-midnight/75 lg:hidden" />
      <header className="site-container w-full pt-8">
        <Link href="/" className="inline-flex origin-left scale-120 items-center gap-2.5 rounded-md">
          <BrandMark />
          <Wordmark />
        </Link>
      </header>
      <main className="site-container flex w-full flex-1 items-center justify-center py-10 lg:justify-end">
        <div className="w-full max-w-md">{children}</div>
      </main>
      <footer className="site-container flex w-full flex-wrap justify-between gap-3 pb-8">
        <p>© 2026 TraceWard AI</p>
        <Link href="/" className="rounded-md font-semibold hover:text-cyan">
          Visit our website
        </Link>
      </footer>
    </div>
  );
}
