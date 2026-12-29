"use client";

import { ChevronDown } from "lucide-react";
import { Fragment, useId, useState } from "react";
import { AlertAnswer } from "@/components/overview/alert-table";
import { DataTable } from "@/components/ui/data-table";
import { SeverityBadge } from "@/components/ui/severity-badge";
import type { NumberedAlert } from "@/lib/assistant";

export interface Column {
  heading: string;
  render: (alertId: string) => React.ReactNode;
}

interface FindingsTableProps {
  alerts: NumberedAlert[];
  columns: Column[];
  renderDetails: (item: NumberedAlert) => React.ReactNode;
}

/** Every alert of a log with extra columns for the AI models. A row opens its explanation and fix. */
export function FindingsTable({ alerts, columns, renderDetails }: FindingsTableProps) {
  const [openId, setOpenId] = useState(alerts.at(0)?.id);
  const tableId = useId();
  const headings = ["Problem", "Source", "Rules", ...columns.map(({ heading }) => heading)];

  return (
    <DataTable headings={headings}>
      {alerts.map((item) => {
        const { id, alert, source } = item;
        const isOpen = id === openId;
        const detailsId = `${tableId}-${id}`;
        return (
          <Fragment key={id}>
            <tr
              onClick={() => setOpenId(isOpen ? undefined : id)}
              className={`cursor-pointer align-top transition-colors ${isOpen ? "bg-sky" : "hover:bg-mist"}`}
            >
              <td>
                <button
                  type="button"
                  aria-expanded={isOpen}
                  aria-controls={detailsId}
                  className="flex cursor-pointer items-start gap-2 text-left font-semibold text-ocean"
                >
                  <ChevronDown
                    className={`mt-1 size-4 shrink-0 transition-transform ${isOpen ? "rotate-180" : ""}`}
                    aria-hidden
                  />
                  {alert.title}
                </button>
              </td>
              <td className="font-mono">{source}</td>
              <td>
                <SeverityBadge severity={alert.severity} />
              </td>
              {columns.map(({ heading, render }) => (
                <td key={heading}>{render(id)}</td>
              ))}
            </tr>
            <tr id={detailsId} hidden={!isOpen}>
              <td colSpan={headings.length} className="p-0!">
                <AlertAnswer alert={alert}>{renderDetails(item)}</AlertAnswer>
              </td>
            </tr>
          </Fragment>
        );
      })}
    </DataTable>
  );
}
