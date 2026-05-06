import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

export default function BottleneckChart({
  bottlenecks,
}: {
  bottlenecks: Array<{
    activity: string;
    avg_duration_seconds: number;
    median_duration: number;
    p95_duration: number;
    frequency: number;
    is_bottleneck: boolean;
  }>;
}) {
  const data = bottlenecks.map((b) => ({ ...b, avg_minutes: b.avg_duration_seconds / 60 }));
  return (
    <div className="rounded bg-white p-4 shadow">
      <h2 className="mb-3 text-lg font-semibold">Activity Duration Analysis</h2>
      <div className="h-[350px]">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data} layout="vertical" margin={{ left: 30 }}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis type="number" />
            <YAxis dataKey="activity" type="category" width={140} />
            <Tooltip />
            <Bar dataKey="avg_minutes" fill="#3b82f6">
              {data.map((entry) => (
                <Cell key={entry.activity} fill={entry.is_bottleneck ? "#ef4444" : "#3b82f6"} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
