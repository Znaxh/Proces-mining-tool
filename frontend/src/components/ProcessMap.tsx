import ReactFlow, { Background, Controls, MiniMap, type Edge, type Node } from "reactflow";
import "reactflow/dist/style.css";

type Props = {
  nodes: Array<{ id: string; label: string; frequency: number; avg_duration_seconds: number; position: { x: number; y: number } }>;
  edges: Array<{ id: string; source: string; target: string; frequency: number; label: string }>;
  bottlenecks: Array<{ activity: string; is_bottleneck: boolean }>;
};

export default function ProcessMap({ nodes, edges, bottlenecks }: Props) {
  const bottleneckSet = new Set(bottlenecks.filter((b) => b.is_bottleneck).map((b) => b.activity));
  const maxFreq = Math.max(...nodes.map((n) => n.frequency), 1);
  const flowNodes: Node[] = nodes.map((n) => {
    const intensity = Math.round((n.frequency / maxFreq) * 155) + 100;
    return {
      id: n.id,
      data: { label: `${n.label}\n${Math.round(n.avg_duration_seconds)}s` },
      position: n.position,
      style: {
        background: `rgb(${255 - intensity}, ${255 - intensity / 3}, 255)`,
        border: bottleneckSet.has(n.label) ? "2px solid #ef4444" : "1px solid #94a3b8",
        whiteSpace: "pre-line",
      },
    };
  });
  const maxEdge = Math.max(...edges.map((e) => e.frequency), 1);
  const flowEdges: Edge[] = edges.map((e) => ({
    id: e.id,
    source: e.source,
    target: e.target,
    label: e.label,
    style: { strokeWidth: 1 + (e.frequency / maxEdge) * 4 },
  }));

  return (
    <div className="h-[500px] rounded bg-white p-2 shadow">
      <h2 className="mb-2 text-lg font-semibold">Process Map</h2>
      <ReactFlow nodes={flowNodes} edges={flowEdges} fitView>
        <MiniMap />
        <Controls />
        <Background />
      </ReactFlow>
    </div>
  );
}
