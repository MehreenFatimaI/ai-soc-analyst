import {
  FileText,
  History,
  House,
  LayoutDashboard,
  type LucideIcon,
  ShieldCheck,
  Upload,
} from "lucide-react";

interface NavigationItem {
  label: string;
  icon: LucideIcon;
  href: string;
}

export const NAVIGATION: NavigationItem[] = [
  { label: "Dashboard", icon: LayoutDashboard, href: "/dashboard" },
  { label: "Analyze logs", icon: Upload, href: "/dashboard/analyze" },
  { label: "Response review", icon: ShieldCheck, href: "/dashboard/response" },
  { label: "Reports", icon: FileText, href: "/dashboard/reports" },
  { label: "History", icon: History, href: "/history" },
  { label: "Website", icon: House, href: "/" },
];
