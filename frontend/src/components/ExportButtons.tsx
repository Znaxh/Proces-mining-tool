const download = async (endpoint: string, filename: string) => {
  const res = await fetch(`http://localhost:8000${endpoint}`, { method: "POST" });
  if (!res.ok) {
    alert("Export failed. Run process mining first.");
    return;
  }
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
};

export default function ExportButtons() {
  return (
    <div className="flex gap-3 pb-4">
      <button onClick={() => void download("/report/json", "process_report.json")} className="rounded bg-slate-700 px-4 py-2 text-white">
        Export JSON
      </button>
      <button onClick={() => void download("/report/pdf", "process_report.pdf")} className="rounded bg-red-700 px-4 py-2 text-white">
        Export PDF Report
      </button>
      <button onClick={() => void download("/report/markdown", "process_report.md")} className="rounded bg-emerald-700 px-4 py-2 text-white">
        Export Markdown
      </button>
    </div>
  );
}
