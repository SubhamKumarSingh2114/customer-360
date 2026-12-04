import { useQuery } from "@tanstack/react-query";
import { api } from "../services/api";
import { AuditHistoryItem } from "../types";

export default function AuditHistoryPage() {
  const { data, isLoading } = useQuery<{ items: AuditHistoryItem[]; total: number }>({
    queryKey: ["audit-history"],
    queryFn: async () => (await api.get("/audit-history", { params: { page_size: 50 } })).data,
  });

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-bold text-slate-900">Audit History</h2>
        <p className="text-sm text-slate-500">Complete audit trail for manual customer corrections and merges</p>
      </div>

      <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
        <table className="w-full text-sm text-left">
          <thead className="bg-slate-50 border-b border-slate-200 text-xs uppercase text-slate-500">
            <tr>
              <th className="px-4 py-3">Customer ID</th>
              <th className="px-4 py-3">Field Changed</th>
              <th className="px-4 py-3">Previous Value</th>
              <th className="px-4 py-3">New Value</th>
              <th className="px-4 py-3">Changed By</th>
              <th className="px-4 py-3">Date & Time</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {isLoading ? (
              <tr><td colSpan={6} className="px-4 py-8 text-center text-slate-500">Loading audit history...</td></tr>
            ) : data?.items.length === 0 ? (
              <tr><td colSpan={6} className="px-4 py-8 text-center text-slate-500">No manual changes recorded yet.</td></tr>
            ) : (
              data?.items.map((a) => (
                <tr key={a.id}>
                  <td className="px-4 py-3 font-mono">#{a.customer_id}</td>
                  <td className="px-4 py-3 font-medium">{a.field_changed}</td>
                  <td className="px-4 py-3 text-slate-500">{a.previous_value || "—"}</td>
                  <td className="px-4 py-3 text-slate-900 font-medium">{a.new_value || "—"}</td>
                  <td className="px-4 py-3">{a.changed_by}</td>
                  <td className="px-4 py-3 text-xs text-slate-500">{new Date(a.created_at).toLocaleString()}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
