import type { Overview } from "@/lib/overview";

export function AttackStages({ tactics }: { tactics: Overview["tactics"] }) {
  const largest = Math.max(1, ...tactics.map(({ alerts }) => alerts));
  return (
    <ul className="space-y-3">
      {tactics.map(({ tactic, alerts }) => (
        <li key={tactic}>
          <div className="mb-1 flex justify-between">
            <span className="text-muted">{tactic}</span>
            <span className="font-medium">{alerts}</span>
          </div>
          <div className="h-2 rounded-r-sm bg-chart-normal" style={{ width: `${(alerts / largest) * 100}%` }} />
        </li>
      ))}
    </ul>
  );
}
