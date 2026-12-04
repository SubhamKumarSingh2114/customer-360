import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { UploadCloud, FileText } from "lucide-react";
import { api } from "../services/api";
import { IngestionJob } from "../types";

export default function DataIngestionPage() {
  const queryClient = useQueryClient();
  const [sourceSystem, setSourceSystem] = useState("Core Banking");
  const [file, setFile] = useState<File | null>(null);
  const [uploadError, setUploadError] = useState("");
  const [lastJob, setLastJob] = useState<IngestionJob | null>(null);

  const { data: jobs } = useQuery<IngestionJob[]>({
    queryKey: ["ingestion-jobs"],
    queryFn: async () => (await api.get("/ingestion/jobs")).data,
  });

  const uploadMutation = useMutation({
    mutationFn: async () => {
      if (!file) throw new Error("Please select a file");
      const formData = new FormData();
      formData.append("source_system", sourceSystem);
      formData.append("file", file);
      const res = await api.post("/ingestion/upload", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      return res.data as IngestionJob;
    },
    onSuccess: (job) => {
      setLastJob(job);
      setFile(null);
      setUploadError("");
      queryClient.invalidateQueries({ queryKey: ["ingestion-jobs"] });
    },
    onError: (err: any) => {
      setUploadError(err.response?.data?.detail || "Upload failed");
    },
  });

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    if (e.dataTransfer.files?.[0]) {
      setFile(e.dataTransfer.files[0]);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-bold text-slate-900">Data Ingestion Pipeline</h2>
        <p className="text-sm text-slate-500">Upload CSV or JSONL files from banking source systems</p>
      </div>

      <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm space-y-4">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 items-end">
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Source System</label>
            <select
              value={sourceSystem}
              onChange={(e) => setSourceSystem(e.target.value)}
              className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white"
            >
              <option value="Core Banking">Core Banking</option>
              <option value="Credit Card">Credit Card</option>
              <option value="Loan System">Loan System</option>
              <option value="Transactions">Transactions</option>
            </select>
          </div>

          <div
            onDragOver={(e) => e.preventDefault()}
            onDrop={handleDrop}
            className="md:col-span-2 border-2 border-dashed border-slate-300 rounded-xl p-4 flex items-center justify-between bg-slate-50"
          >
            <div className="flex items-center gap-3">
              <UploadCloud className="w-6 h-6 text-blue-600" />
              <div className="text-sm">
                {file ? (
                  <span className="font-medium text-slate-900">{file.name}</span>
                ) : (
                  <span className="text-slate-500">Drag & drop CSV/JSONL here, or browse</span>
                )}
              </div>
            </div>
            <label className="px-3 py-1.5 bg-white border border-slate-300 rounded-lg text-xs font-medium cursor-pointer hover:bg-slate-100">
              Browse
              <input
                type="file"
                accept=".csv,.jsonl"
                className="hidden"
                onChange={(e) => setFile(e.target.files?.[0] || null)}
              />
            </label>
          </div>
        </div>

        {uploadError && (
          <div className="p-3 rounded-lg bg-red-50 border border-red-200 text-red-700 text-sm">
            {uploadError}
          </div>
        )}

        {lastJob && (
          <div className="p-4 rounded-lg bg-emerald-50 border border-emerald-200 text-sm text-emerald-900">
            Ingested <strong>{lastJob.filename}</strong> ({lastJob.file_format}): {lastJob.successful_records} succeeded,{" "}
            {lastJob.failed_records} failed, {lastJob.duplicate_records} duplicates.
          </div>
        )}

        <div className="flex justify-end">
          <button
            disabled={!file || uploadMutation.isPending}
            onClick={() => uploadMutation.mutate()}
            className="px-5 py-2.5 bg-blue-600 hover:bg-blue-700 text-white text-sm font-medium rounded-lg disabled:opacity-50"
          >
            {uploadMutation.isPending ? "Ingesting..." : "Start Ingestion"}
          </button>
        </div>
      </div>

      {/* Ingestion History */}
      <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
        <div className="px-5 py-3 border-b border-slate-200 flex items-center gap-2">
          <FileText className="w-4 h-4 text-slate-500" />
          <h3 className="text-sm font-semibold text-slate-800">Ingestion History</h3>
        </div>
        <table className="w-full text-sm text-left">
          <thead className="bg-slate-50 border-b border-slate-200 text-xs uppercase text-slate-500">
            <tr>
              <th className="px-4 py-3">Filename</th>
              <th className="px-4 py-3">Format</th>
              <th className="px-4 py-3">Source System</th>
              <th className="px-4 py-3">Total</th>
              <th className="px-4 py-3">Success</th>
              <th className="px-4 py-3">Failed</th>
              <th className="px-4 py-3">Duplicates</th>
              <th className="px-4 py-3">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {jobs?.map((j) => (
              <tr key={j.id}>
                <td className="px-4 py-3 font-medium">{j.filename}</td>
                <td className="px-4 py-3 font-mono text-xs">{j.file_format}</td>
                <td className="px-4 py-3">{j.source_system}</td>
                <td className="px-4 py-3">{j.total_records}</td>
                <td className="px-4 py-3 text-emerald-700 font-medium">{j.successful_records}</td>
                <td className="px-4 py-3 text-rose-600">{j.failed_records}</td>
                <td className="px-4 py-3 text-amber-600">{j.duplicate_records}</td>
                <td className="px-4 py-3">
                  <span className="px-2 py-0.5 text-xs rounded-full bg-emerald-50 text-emerald-700 font-medium">
                    {j.status}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
