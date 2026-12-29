import type { Metadata } from "next";
import { DM_Mono, Source_Sans_3 } from "next/font/google";
import "./globals.css";

const sourceSans = Source_Sans_3({ variable: "--font-source-sans", subsets: ["latin"] });
const dmMono = DM_Mono({ variable: "--font-dm-mono", subsets: ["latin"], weight: ["400", "500"] });

export const metadata: Metadata = {
  title: { default: "TraceWard AI", template: "%s | TraceWard AI" },
  description: "From raw logs to clear action. An evidence-first security log analyst.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html
      lang="en"
      data-scroll-behavior="smooth"
      className={`motion-safe:scroll-smooth ${sourceSans.variable} ${dmMono.variable} antialiased`}
    >
      <body className="min-h-dvh font-sans text-sm">{children}</body>
    </html>
  );
}
