import {
  CircleArrowRight,
  FileText,
  History,
  House,
  LayoutDashboard,
  type LucideIcon,
  MessageSquareText,
  ShieldCheck,
  Upload,
} from "lucide-react";

interface PlannedItem {
  label: string;
  icon: LucideIcon;
}

interface NavigationItem extends PlannedItem {
  href: string;
}

export const NAVIGATION: NavigationItem[] = [
  { label: "Dashboard", icon: LayoutDashboard, href: "/dashboard" },
  { label: "Analyze logs", icon: Upload, href: "/analyze" },
  { label: "History", icon: History, href: "/history" },
  { label: "Live demo", icon: CircleArrowRight, href: "/overview" },
  { label: "Website", icon: House, href: "/" },
];

export const PLANNED: PlannedItem[] = [
  { label: "Ask the AI analyst", icon: MessageSquareText },
  { label: "Response review", icon: ShieldCheck },
  { label: "Reports", icon: FileText },
];
