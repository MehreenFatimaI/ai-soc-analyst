export const REPOSITORY_URL = "https://github.com/MehreenFatimaI/ai-soc-analyst";
export const CONTACT_URL = `${REPOSITORY_URL}/issues/new`;
export const DEMO_PATH = "/overview";
export const DASHBOARD_PATH = "/dashboard";
export const DASHBOARD_ANALYZE_PATH = "/dashboard/analyze";
export const ANALYZE_PATH = "/analyze";

export interface HeaderLink {
  label: string;
  href: string;
  sections?: string[];
  menu?: { label: string; href: string }[];
}

export const HEADER_LINKS: HeaderLink[] = [
  {
    label: "Features",
    href: "/#features",
    sections: ["log-sources", "features", "dashboard", "analyst"],
    menu: [
      { label: "Core features", href: "/#features" },
      { label: "Supported logs", href: "/#log-sources" },
      { label: "Dashboard", href: "/#dashboard" },
      { label: "AI analyst", href: "/#analyst" },
    ],
  },
  { label: "How it works", href: "/#how-it-works", sections: ["how-it-works"] },
  { label: "Security", href: "/#security", sections: ["security"] },
  {
    label: "Documentation",
    href: "/docs",
    menu: [
      { label: "Log formats", href: "/docs#supported-logs" },
      { label: "Detection rules", href: "/docs#detection-rules" },
      { label: "Severity", href: "/docs#severity" },
      { label: "Privacy policy", href: "/privacy" },
    ],
  },
];
