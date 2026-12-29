"use client";

import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { clockTime, type TimelineBar } from "@/lib/overview";

const AXIS_TICK = { fill: "var(--color-muted)", fontSize: 11 };
const BAR = { radius: [4, 4, 0, 0] as [number, number, number, number], maxBarSize: 24, isAnimationActive: false };

export function ActivityChart({ timeline }: { timeline: TimelineBar[] }) {
  if (!timeline.length) {
    return <p className="py-6 text-center text-muted">The log has no readable times.</p>;
  }
  return (
    <>
      <div className="h-52">
        <ResponsiveContainer width="100%" height="100%" initialDimension={{ width: 320, height: 208 }}>
          <BarChart data={timeline} barGap={2} margin={{ top: 4, right: 0, bottom: 0, left: -28 }}>
            <CartesianGrid vertical={false} stroke="var(--color-line)" />
            <XAxis dataKey="start" tickFormatter={clockTime} tick={AXIS_TICK} tickLine={false} stroke="var(--color-line)" />
            <YAxis allowDecimals={false} tick={AXIS_TICK} tickLine={false} axisLine={false} />
            <Tooltip
              labelFormatter={(start) => `From ${clockTime(String(start))}`}
              cursor={{ fill: "var(--color-raised)" }}
              contentStyle={{ background: "var(--color-raised)", border: "1px solid var(--color-line)", borderRadius: 8 }}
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
            <Bar dataKey="normal" name="Normal" fill="var(--color-chart-normal)" {...BAR} />
            <Bar dataKey="suspicious" name="Suspicious" fill="var(--color-chart-suspicious)" {...BAR} />
          </BarChart>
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
