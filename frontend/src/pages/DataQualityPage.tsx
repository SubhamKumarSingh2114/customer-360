import { useQuery } from "@tanstack/react-query";
import { api } from "../services/api";

export default function DataQualityPage() {
  const { data: summary } = useQuery({
    queryKey: ["dq-summary"],
    queryFn: async () => (await api.get("/data-quality/summary")).data,
  });

  const { data: issues } = useQuery({
    queryKey: ["dq-issues"],
    queryFn: async () => (await api.get("/data-quality/issues", { params: { page_size: 25 } })).data,
  });

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-bold text-slate-900">Data Quality Report</h2>
        <p className="text-sm text-slate-500">Validation, standardization, and missing-field metrics</p>
      </div>

      {summary && (
        <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
          <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
            <div className="text-xs text-slate-500">Data Quality Score</div>
            <div className="text-2xl font-bold text-emerald-600">{summary.data_quality_percentage}%</div>
          </div>
          <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
            <div className="text-xs text-slate-500">Total Records</div>
            <div className="text-2xl font-bold">{summary.total_records.toLocaleString()}</div>
          </div>
          <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
            <div className="text-xs text-slate-500">Missing Email</div>
            <div className="text-2xl font-bold text-amber-600">{summary.missing_email_count}</div>
          </div>
          <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
            <div className="text-xs text-slate-500">Missing Phone</div>
            <div className="text-2xl font-bold text-amber-600">{summary.missing_phone_count}</div>
          </div>
          <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
            <div className="text-xs text-slate-500">Duplicate Source IDs</div>
            <div className="text-2xl font-bold text-rose-600">{summary.duplicate_source_ids}</div>
          </div>
        </div>
      )}

      <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
        <table className="w-full text-sm text-left">
          <thead className="bg-slate-50 border-b border-slate-200 text-xs uppercase text-slate-500">
            <tr>
              <th className="px-4 py-3">Source System</th>
              <th className="px-4 py-3">Source ID</th>
              <th className="px-4 py-3">Field</th>
              <th className="px-4 py-3">Issue Type</th>
              <th className="px-4 py-3">Description</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {issues?.items.map((i: any) => (
              <tr key={i.id}>
                <td className="px-4 py-3">{i.source_system}</td>
                <td className="px-4 py-3 font-mono">{i.source_customer_id || "—"}</td>
                <td className="px-4 py-3 font-medium">{i.field_name}</td>
                <td className="px-4 py-3 text-amber-700">{i.issue_type}</td>
                <td className="px-4 py-3 text-slate-600">{i.description}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
