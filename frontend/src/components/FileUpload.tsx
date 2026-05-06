import { ChangeEvent, useState } from "react";
import type { Dispatch, SetStateAction } from "react";
import type { MiningResult } from "../App";

type Props = { setResult: Dispatch<SetStateAction<MiningResult | null>> };

export default function FileUpload({ setResult }: Props) {
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleFile = async (selected: File) => {
    setFile(selected);
    setError(null);
    const form = new FormData();
    form.append("file", selected);
    const res = await fetch("http://localhost:8000/upload", { method: "POST", body: form });
    const json = await res.json();
    if (!json.success) {
      setError(json.error || "Upload validation failed");
      setPreview(null);
      return;
    }
    setPreview(json.data);
  };

  const onChange = (e: ChangeEvent<HTMLInputElement>) => {
    const selected = e.target.files?.[0];
    if (selected) {
      void handleFile(selected);
    }
  };

  const runMining = async () => {
    if (!file) return;
    setLoading(true);
    setError(null);
    const form = new FormData();
    form.append("file", file);
    const res = await fetch("http://localhost:8000/mine", { method: "POST", body: form });
    const json = await res.json();
    setLoading(false);
    if (!json.success) {
      setError(json.error || "Mining failed");
      return;
    }
    setResult(json.data);
  };

  return (
    <div className="rounded-lg bg-white p-5 shadow">
      <label className="flex cursor-pointer items-center justify-center rounded border-2 border-dashed border-slate-300 p-8 text-slate-600 hover:bg-slate-50">
        <input type="file" accept=".csv" onChange={onChange} className="hidden" />
        Drag and drop or click to upload CSV event log
      </label>
      {preview && (
        <div className="mt-4 space-y-2 text-sm">
          <p>Rows: {preview.row_count} | Cases: {preview.case_count}</p>
          <div className="grid gap-1">
            {Object.entries(preview.validation.required).map(([col, found]) => (
              <p key={col} className={found ? "text-green-700" : "text-red-700"}>
                {found ? "✓" : "✗"} {col}
              </p>
            ))}
          </div>
          <button
            onClick={runMining}
            disabled={loading || !file}
            className="rounded bg-blue-600 px-4 py-2 text-white disabled:bg-slate-400"
          >
            {loading ? "Running..." : "Run Process Mining"}
          </button>
        </div>
      )}
      {error && <p className="mt-3 text-sm text-red-700">{error}</p>}
    </div>
  );
}
