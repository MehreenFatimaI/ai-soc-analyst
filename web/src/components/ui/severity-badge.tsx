import { CircleAlert, Info, type LucideIcon, OctagonAlert, TriangleAlert } from "lucide-react";
import type { Severity } from "@/lib/overview";

const BADGES: Record<Severity, { label: string; icon: LucideIcon; className: string }> = {
  critical: { label: "Critical", icon: OctagonAlert, className: "bg-critical/15 text-critical" },
  high: { label: "High", icon: TriangleAlert, className: "bg-high/15 text-high" },
  medium: { label: "Medium", icon: CircleAlert, className: "bg-cyan/10 text-cyan" },
  low: { label: "Low", icon: Info, className: "bg-raised text-muted" },
};

export function SeverityBadge({ severity }: { severity: Severity }) {
  const { label, icon: Icon, className } = BADGES[severity];
  return (
    <span className={`inline-flex items-center gap-1 rounded-md px-2 py-0.5 text-xs font-medium ${className}`}>
      <Icon className="size-3" aria-hidden />
      {label}
    </span>
  );
}
