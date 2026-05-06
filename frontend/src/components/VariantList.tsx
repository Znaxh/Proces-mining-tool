export default function VariantList({
  variants,
}: {
  variants: Array<{
    variant_id: string;
    activity_sequence: string[];
    case_count: number;
    percentage: number;
    avg_case_duration: number;
    is_happy_path: boolean;
  }>;
}) {
  return (
    <div className="rounded bg-white p-4 shadow">
      <h2 className="mb-3 text-lg font-semibold">Process Variants</h2>
      <div className="space-y-3">
        {variants.map((v, idx) => (
          <div key={v.variant_id} className={`rounded border p-3 ${v.is_happy_path ? "border-green-500 bg-green-50" : "border-slate-200"}`}>
            <div className="mb-2 flex items-center justify-between">
              <p className="font-semibold">
                #{idx + 1} {v.variant_id} {v.is_happy_path ? <span className="ml-2 rounded bg-green-600 px-2 py-1 text-xs text-white">Happy Path</span> : null}
              </p>
              <p className="text-sm">{v.case_count} cases ({v.percentage.toFixed(1)}%)</p>
            </div>
            <div className="mb-2 flex flex-wrap gap-2">
              {v.activity_sequence.map((a) => (
                <span key={`${v.variant_id}-${a}`} className="rounded bg-slate-100 px-2 py-1 text-xs">{a}</span>
              ))}
            </div>
            <div className="h-2 w-full rounded bg-slate-200">
              <div className="h-2 rounded bg-blue-500" style={{ width: `${Math.min(v.percentage, 100)}%` }} />
            </div>
            <p className="mt-1 text-xs text-slate-600">Avg duration: {(v.avg_case_duration / 3600).toFixed(1)}h</p>
          </div>
        ))}
      </div>
    </div>
  );
}
