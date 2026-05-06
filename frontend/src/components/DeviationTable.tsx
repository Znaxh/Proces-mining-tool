import { useMemo, useState } from "react";

const badgeColor: Record<string, string> = {
  SKIPPED_STEP: "bg-amber-100 text-amber-800",
  EXTRA_STEP: "bg-blue-100 text-blue-800",
  REORDERED: "bg-purple-100 text-purple-800",
  REPEATED: "bg-red-100 text-red-800",
};

export default function DeviationTable({
  deviations,
}: {
  deviations: Array<{
    case_id: string;
    deviation_type: string;
    description: string;
    activities_actual: string[];
    activities_expected: string[];
  }>;
}) {
  const [filter, setFilter] = useState("ALL");
  const [page, setPage] = useState(1);
  const filtered = useMemo(
    () => deviations.filter((d) => filter === "ALL" || d.deviation_type === filter),
    [deviations, filter]
  );
  const pageSize = 20;
  const paginated = filtered.slice((page - 1) * pageSize, page * pageSize);

  return (
    <div className="rounded bg-white p-4 shadow">
      <div className="mb-2 flex items-center justify-between">
        <h2 className="text-lg font-semibold">Deviation Cases</h2>
        <select className="rounded border p-1 text-sm" onChange={(e) => setFilter(e.target.value)}>
          {["ALL", "SKIPPED_STEP", "EXTRA_STEP", "REORDERED", "REPEATED"].map((opt) => (
            <option key={opt}>{opt}</option>
          ))}
        </select>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead className="bg-slate-100">
            <tr>
              <th className="p-2 text-left">Case ID</th>
              <th className="p-2 text-left">Deviation Type</th>
              <th className="p-2 text-left">Description</th>
              <th className="p-2 text-left">Expected Path</th>
              <th className="p-2 text-left">Actual Path</th>
            </tr>
          </thead>
          <tbody>
            {paginated.map((d, idx) => (
              <tr key={`${d.case_id}-${idx}`} className="border-b">
                <td className="p-2">{d.case_id}</td>
                <td className="p-2">
                  <span className={`rounded px-2 py-1 text-xs ${badgeColor[d.deviation_type] || "bg-slate-100"}`}>
                    {d.deviation_type}
                  </span>
                </td>
                <td className="p-2">{d.description}</td>
                <td className="p-2">{d.activities_expected.join(" > ")}</td>
                <td className="p-2">{d.activities_actual.join(" > ")}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="mt-2 flex items-center justify-end gap-2">
        <button className="rounded border px-2 py-1" disabled={page === 1} onClick={() => setPage((p) => p - 1)}>
          Prev
        </button>
        <span>{page}</span>
        <button
          className="rounded border px-2 py-1"
          disabled={page * pageSize >= filtered.length}
          onClick={() => setPage((p) => p + 1)}
        >
          Next
        </button>
      </div>
    </div>
  );
}
