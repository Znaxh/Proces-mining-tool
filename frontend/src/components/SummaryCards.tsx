import type { MiningResult } from "../App";

const humanTime = (seconds: number) => {
  const d = Math.floor(seconds / 86400);
  const h = Math.floor((seconds % 86400) / 3600);
  const m = Math.floor((seconds % 3600) / 60);
  return `${d}d ${h}h ${m}m`;
};

export default function SummaryCards({ result }: { result: MiningResult }) {
  const conformance = result.mining.conformance_rate;
  const happy = result.analysis.kpis.happy_path_percentage;
  const rework = result.analysis.kpis.rework_rate;
  const health = (conformance * 0.4) + ((1 - rework) * 0.3 * 100) + ((happy / 100) * 0.3 * 100);
  const confColor = conformance > 80 ? "text-green-700" : conformance >= 60 ? "text-amber-700" : "text-red-700";
  const healthColor = health > 80 ? "text-green-700" : health >= 60 ? "text-amber-700" : "text-red-700";

  const cards = [
    ["Total Cases", result.mining.total_cases.toString(), ""],
    ["Total Events", result.mining.total_events.toString(), ""],
    ["Unique Activities", new Set(result.mining.nodes.map((n) => n.label)).size.toString(), ""],
    ["Conformance Rate", `${conformance.toFixed(2)}%`, confColor],
    ["Avg Throughput Time", humanTime(result.analysis.kpis.throughput_time_seconds.avg), ""],
    ["Process Health Score", `${health.toFixed(2)}/100`, healthColor],
  ];

  return (
    <div className="grid grid-cols-1 gap-3 md:grid-cols-3 lg:grid-cols-6">
      {cards.map(([title, value, color]) => (
        <div key={title} className="rounded bg-white p-4 shadow">
          <p className="text-xs text-slate-500">{title}</p>
          <p className={`text-xl font-semibold ${color}`}>{value}</p>
        </div>
      ))}
    </div>
  );
}
