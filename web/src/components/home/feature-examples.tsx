import { Check, X } from "lucide-react";

const DETECTIONS = [
  { text: "/products.php?id=1' OR 1=1--", finding: "SQL injection" },
  { text: "/download.php?file=../../etc/passwd", finding: "Path traversal" },
  { text: "Failed password for ali (8 times)", finding: "Brute force" },
];

const STAGES = [
  { name: "Credential access", technique: "T1110" },
  { name: "Initial access", technique: "T1078" },
  { name: "Privilege escalation", technique: "T1548.003" },
  { name: "Persistence", technique: "T1136.001" },
];

const ALERT_ROWS = [20, 60, 100, 140];

export function DetectionExample() {
  return (
    <ul className="space-y-2">
      {DETECTIONS.map(({ text, finding }) => (
        <li
          key={finding}
          className="flex flex-wrap items-center justify-between gap-2 rounded-xl bg-white/10 px-4 py-3"
        >
          <span className="min-w-0 truncate font-mono text-xs text-white/80 sm:text-sm">{text}</span>
          <span className="rounded-full bg-critical px-3 py-1 text-xs font-semibold text-navy">{finding}</span>
        </li>
      ))}
    </ul>
  );
}

export function CorrelationExample() {
  return (
    <svg viewBox="0 0 360 160" className="w-full" fill="none">
      {ALERT_ROWS.map((y) => (
        <g key={y}>
          <path d={`M96 ${y}C180 ${y} 170 80 232 80`} className="stroke-ocean" strokeWidth="2" />
          <rect x="1" y={y - 13} width="96" height="26" rx="13" className="fill-white stroke-rule" />
          <circle cx="17" cy={y} r="4" className="fill-chart-suspicious" />
          <rect x="29" y={y - 3} width="52" height="6" rx="3" className="fill-rule" />
        </g>
      ))}
      <rect x="232" y="44" width="127" height="72" rx="16" className="fill-navy" />
      <text x="295" y="76" textAnchor="middle" className="fill-white text-[15px] font-semibold">
        1 incident
      </text>
      <text x="295" y="97" textAnchor="middle" className="fill-white/80 text-[13px]">
        4 alerts
      </text>
    </svg>
  );
}

export function StagesExample() {
  return (
    <ol>
      {STAGES.map(({ name, technique }) => (
        <li key={name} className="group relative flex items-center gap-3 pb-4 last:pb-0">
          <span className="absolute top-3 left-[5px] h-full w-0.5 bg-rule group-last:hidden" />
          <span className="relative size-3 rounded-full bg-ocean" />
          <span className="font-medium">{name}</span>
          <span className="ml-auto font-mono text-xs text-slate">{technique}</span>
        </li>
      ))}
    </ol>
  );
}

export function ChatExample() {
  return (
    <div className="space-y-2.5">
      <p className="ml-auto w-fit rounded-2xl rounded-br-sm bg-navy px-4 py-2.5 text-white">
        Who logged in after the failures?
      </p>
      <p className="w-fit rounded-2xl rounded-bl-sm bg-white px-4 py-2.5">
        ali, from 198.51.100.23. <span className="font-mono text-xs font-medium text-ocean">line 34</span>
      </p>
    </div>
  );
}

export function ApprovalExample() {
  return (
    <div>
      <p className="rounded-xl bg-navy px-4 py-3 font-mono text-xs leading-5 break-words text-white">
        iptables -I INPUT -s 198.51.100.23 -j DROP
      </p>
      <div className="mt-3 grid grid-cols-2 gap-2 font-semibold">
        <span className="flex items-center justify-center gap-2 rounded-lg bg-sky py-2.5">
          <Check className="size-4" /> Approve
        </span>
        <span className="flex items-center justify-center gap-2 rounded-lg border border-rule py-2.5 text-slate">
          <X className="size-4" /> Reject
        </span>
      </div>
    </div>
  );
}
