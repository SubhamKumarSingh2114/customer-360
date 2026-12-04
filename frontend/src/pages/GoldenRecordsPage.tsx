import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { Search } from "lucide-react";
import { api } from "../services/api";

export default function GoldenRecordsPage() {
  const [search, setSearch] = useState("");

  const { data, isLoading } = useQuery<{ items: any[]; total: number }>({
    queryKey: ["golden-records", search],
    queryFn: async () =>
      (await api.get("/golden-records", { params: { search: search || undefined, page_size: 25 } })).data,
  });

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-bold text-slate-900">Golden Records</h2>
        <p className="text-sm text-slate-500">Consolidated customer profiles with source-system ID mappings</p>
      </div>

      <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
        <div className="relative max-w-md">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
          <input
            type="text"
            placeholder="Search Golden Records..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full pl-9 pr-3 py-2 border border-slate-300 rounded-lg text-sm"
          />
        </div>
      </div>

      <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
        <table className="w-full text-sm text-left">
          <thead className="bg-slate-50 border-b border-slate-200 text-xs uppercase text-slate-500">
            <tr>
              <th className="px-4 py-3">Golden Record ID</th>
              <th className="px-4 py-3">Full Name</th>
              <th className="px-4 py-3">Email</th>
              <th className="px-4 py-3">Source Mappings</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {isLoading ? (
              <tr>
                <td colSpan={4} className="px-4 py-8 text-center text-slate-500">Loading Golden Records...</td>
              </tr>
            ) : (
              data?.items.map((gr) => (
                <tr key={gr.id} className="hover:bg-slate-50">
                  <td className="px-4 py-3 font-mono font-medium text-blue-600">
                    <Link to={`/customers/${gr.id}`} className="hover:underline">{gr.golden_record_id}</Link>
                  </td>
                  <td className="px-4 py-3 font-medium">{gr.full_name}</td>
                  <td className="px-4 py-3 text-slate-600">{gr.email || "—"}</td>
                  <td className="px-4 py-3">
                    <div className="flex flex-wrap gap-1.5">
                      {gr.sources?.map((s: any) => (
                        <span key={`${s.source_system}-${s.source_customer_id}`} className="px-2 py-0.5 text-xs rounded bg-slate-100 text-slate-700 font-mono">
                          {s.source_system}: {s.source_customer_id}
                        </span>
                      ))}
                    </div>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
