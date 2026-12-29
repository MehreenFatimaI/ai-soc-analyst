interface DataTableProps {
  headings: string[];
  children: React.ReactNode;
}

export function DataTable({ headings, children }: DataTableProps) {
  return (
    <div className="@container overflow-x-auto">
      <table className="w-full min-w-160 text-left [&_td]:py-2.5 [&_td]:pr-4 [&_td]:pl-2 [&_td>span]:text-sm">
        <thead className="border-b-2 border-navy">
          <tr>
            {headings.map((heading) => (
              <th key={heading} className="py-2 pr-4 pl-2 font-semibold whitespace-nowrap">
                {heading}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-rule border-b border-rule">{children}</tbody>
      </table>
    </div>
  );
}
