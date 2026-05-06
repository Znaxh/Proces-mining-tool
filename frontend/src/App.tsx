import { useState } from "react";
import FileUpload from "./components/FileUpload";
import SummaryCards from "./components/SummaryCards";
import ProcessMap from "./components/ProcessMap";
import BottleneckChart from "./components/BottleneckChart";
import DeviationTable from "./components/DeviationTable";
import VariantList from "./components/VariantList";
import ExportButtons from "./components/ExportButtons";

export type MiningResult = {
  preview: { row_count: number; case_count: number; validation: Record<string, Record<string, boolean>> };
  notes: string[];
  mining: {
    nodes: Array<{ id: string; label: string; frequency: number; avg_duration_seconds: number; position: { x: number; y: number } }>;
    edges: Array<{ id: string; source: string; target: string; frequency: number; label: string }>;
    conformance_rate: number;
    total_cases: number;
    total_events: number;
  };
  analysis: {
    bottlenecks: Array<{
      activity: string;
      avg_duration_seconds: number;
      median_duration: number;
      p95_duration: number;
      frequency: number;
      total_time_consumed: number;
      is_bottleneck: boolean;
    }>;
    deviations: Array<{
      case_id: string;
      deviation_type: string;
      description: string;
      activities_actual: string[];
      activities_expected: string[];
    }>;
    variants: Array<{
      variant_id: string;
      activity_sequence: string[];
      case_count: number;
      percentage: number;
      avg_case_duration: number;
      is_happy_path: boolean;
    }>;
    kpis: {
      throughput_time_seconds: { avg: number; min: number; max: number; median: number };
      rework_rate: number;
      compliance_rate: number;
      happy_path_percentage: number;
    };
  };
};

function App() {
  const [result, setResult] = useState<MiningResult | null>(null);

  return (
    <div className="min-h-screen bg-slate-100 p-6">
      <div className="mx-auto max-w-7xl space-y-6">
        <h1 className="text-3xl font-bold text-slate-900">Business Process Mining Tool</h1>
        <FileUpload setResult={setResult} />
        {result && (
          <>
            <SummaryCards result={result} />
            <ProcessMap nodes={result.mining.nodes} edges={result.mining.edges} bottlenecks={result.analysis.bottlenecks} />
            <BottleneckChart bottlenecks={result.analysis.bottlenecks} />
            <DeviationTable deviations={result.analysis.deviations} />
            <VariantList variants={result.analysis.variants} />
            <ExportButtons />
          </>
        )}
      </div>
    </div>
  );
}

export default App;
