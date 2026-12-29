"use client";

import { Area, AreaChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { clockTime, type TimelineBar } from "@/lib/overview";

const AXIS_TICK = { fill: "var(--color-muted)", fontSize: 11 };
const AREA = {
  type: "monotone",
  strokeWidth: 2,
  fillOpacity: 0.16,
  activeDot: { r: 5 },
  isAnimationActive: false,
} as const;
const MAX_DOTS = 60;

interface ActivityChartProps {
  timeline: TimelineBar[];
  className?: string;
}

export function ActivityChart({ timeline, className = "h-52" }: ActivityChartProps) {
  if (!timeline.length) {
    return <p className="py-6 text-center text-muted">The log has no readable times.</p>;
  }
  const dot = timeline.length <= MAX_DOTS && { r: 3, fillOpacity: 1 };
  return (
    <>
      <div className={className}>
        <ResponsiveContainer width="100%" height="100%" initialDimension={{ width: 320, height: 208 }}>
          <AreaChart data={timeline} margin={{ top: 4, right: 8, bottom: 0, left: -28 }}>
            <CartesianGrid vertical={false} stroke="var(--color-line)" />
            <XAxis
              dataKey="start"
              tickFormatter={clockTime}
              tick={AXIS_TICK}
              tickLine={false}
              stroke="var(--color-line)"
            />
            <YAxis allowDecimals={false} tick={AXIS_TICK} tickLine={false} axisLine={false} />
            <Tooltip
              labelFormatter={(start) => `From ${clockTime(String(start))}`}
              cursor={{ stroke: "var(--color-muted)" }}
              contentStyle={{
                background: "var(--color-raised)",
                border: "1px solid var(--color-line)",
                borderRadius: 8,
              }}
              itemStyle={{ color: "var(--color-ink)" }}
            />
            <Legend
              verticalAlign="top"
              align="left"
              iconType="circle"
              iconSize={8}
              wrapperStyle={{ left: 0, paddingBottom: 8 }}
              formatter={(name) => <span className="text-xs text-muted">{name}</span>}
            />
            <Area
              dataKey="normal"
              name="Normal"
              stroke="var(--color-chart-normal)"
              fill="var(--color-chart-normal)"
              dot={dot}
              {...AREA}
            />
            <Area
              dataKey="suspicious"
              name="Suspicious"
              stroke="var(--color-chart-suspicious)"
              fill="var(--color-chart-suspicious)"
              dot={dot}
              {...AREA}
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>
      <details className="mt-3 text-xs text-muted">
        <summary className="cursor-pointer">Show as table</summary>
        <table className="mt-2 w-full text-left">
          <thead>
            <tr>
              <th className="font-medium">From</th>
              <th className="font-medium">Normal</th>
              <th className="font-medium">Suspicious</th>
            </tr>
          </thead>
          <tbody>
            {timeline.map((bar) => (
              <tr key={bar.start}>
                <td className="font-mono">{clockTime(bar.start)}</td>
                <td>{bar.normal}</td>
                <td>{bar.suspicious}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </details>
    </>
  );
}
