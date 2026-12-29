import {
  FileText,
  Grid3x3,
  LayoutDashboard,
  type LucideIcon,
  MessageSquareText,
  ScanSearch,
  Settings,
  ShieldCheck,
  TriangleAlert,
  Upload,
} from "lucide-react";

export interface NavigationItem {
  label: string;
  icon: LucideIcon;
  href?: "/overview";
}

export const NAVIGATION: NavigationItem[] = [
  { label: "Overview", icon: LayoutDashboard, href: "/overview" },
  { label: "Log sources", icon: Upload },
  { label: "Incidents", icon: TriangleAlert },
  { label: "Log explorer", icon: ScanSearch },
  { label: "MITRE coverage", icon: Grid3x3 },
  { label: "Ask the log", icon: MessageSquareText },
  { label: "Response review", icon: ShieldCheck },
  { label: "Reports", icon: FileText },
  { label: "Settings", icon: Settings },
];
