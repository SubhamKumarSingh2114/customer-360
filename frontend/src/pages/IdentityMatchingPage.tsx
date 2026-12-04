import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Check, X, Play } from "lucide-react";
import { api } from "../services/api";
import { MatchCandidateItem } from "../types";
import { useAuth } from "../hooks/useAuth";

export default function IdentityMatchingPage() {
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const [statusFilter, setStatusFilter] = useState("Pending");

  const { data, isLoading } = useQuery<{ items: MatchCandidateItem[]; total: number }>({
    queryKey: ["match-candidates", statusFilter],
    queryFn: async () =>
      (await api.get("/matching/candidates", { params: { status: statusFilter || undefined, page_size: 20 } })).data,
  });

  const runMutation = useMutation({
    mutationFn: async () => (await api.post("/matching/run", { threshold: 85.0 })).data,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["match-candidates"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard-overview"] });
    },
  });

  const reviewMutation = useMutation({
    mutationFn: async ({ id, decision }: { id: number; decision: "Approved" | "Rejected" }) =>
      (await api.post("/matching/review", { match_candidate_id: id, decision })).data,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["match-candidates"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard-overview"] });
    },
  });

  const canReview = user?.role === "Admin" || user?.role === "Reviewer";

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-slate-900">Identity Matching & Review</h2>
          <p className="text-sm text-slate-500">
            Exact + RapidFuzz (85% threshold) + Union-Find grouping. Uncertain matches require manual review.
          </p>
        </div>

        {(user?.role === "Admin" || user?.role === "Data Analyst") && (
          <button
            onClick={() => runMutation.mutate()}
            disabled={runMutation.isPending}
            className="flex items-center gap-2 px-4 py-2 rounded-lg bg-blue-600 hover:bg-blue-700 text-white text-sm font-medium disabled:opacity-50"
          >
            <Play className="w-4 h-4" />
            {runMutation.isPending ? "Running Engine..." : "Run Matching Engine"}
          </button>
        )}
      </div>

      <div className="flex gap-2">
        {["Pending", "Approved", "Rejected", ""].map((s) => (
          <button
            key={s || "All"}
            onClick={() => setStatusFilter(s)}
            className={`px-3 py-1.5 rounded-lg text-xs font-medium border ${
              statusFilter === s
                ? "bg-blue-600 text-white border-blue-600"
                : "bg-white text-slate-600 border-slate-300 hover:bg-slate-50"
            }`}
          >
            {s || "All"}
          </button>
        ))}
      </div>

      <div className="space-y-4">
        {isLoading ? (
          <div className="text-sm text-slate-500">Loading match candidates...</div>
        ) : data?.items.length === 0 ? (
          <div className="bg-white rounded-xl border border-slate-200 p-8 text-center text-sm text-slate-500">
            No match candidates found for this filter.
          </div>
        ) : (
          data?.items.map((mc) => (
            <div key={mc.id} className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-3">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <span className="px-2.5 py-0.5 text-xs font-semibold rounded-full bg-amber-50 text-amber-700">
                    {mc.classification}
                  </span>
                  <span className="text-xs text-slate-500">
                    Name Similarity: <strong>{mc.name_similarity}%</strong> | Address Similarity:{" "}
                    <strong>{mc.address_similarity}%</strong>
                  </span>
                </div>
                <span className="text-xs font-medium text-slate-600">Status: {mc.review_status}</span>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
                  <div className="text-xs font-semibold text-blue-700 mb-1">
                    Record A ({mc.record_a.source_system} — {mc.record_a.source_customer_id})
                  </div>
                  <div className="font-medium">{mc.record_a.full_name}</div>
                  <div className="text-xs text-slate-600">{mc.record_a.email || "No email"}</div>
                  <div className="text-xs text-slate-600 font-mono">{mc.record_a.phone || "No phone"}</div>
                  <div className="text-xs text-slate-500">{mc.record_a.address || "No address"}</div>
                </div>

                <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
                  <div className="text-xs font-semibold text-indigo-700 mb-1">
                    Record B ({mc.record_b.source_system} — {mc.record_b.source_customer_id})
                  </div>
                  <div className="font-medium">{mc.record_b.full_name}</div>
                  <div className="text-xs text-slate-600">{mc.record_b.email || "No email"}</div>
                  <div className="text-xs text-slate-600 font-mono">{mc.record_b.phone || "No phone"}</div>
                  <div className="text-xs text-slate-500">{mc.record_b.address || "No address"}</div>
                </div>
              </div>

              {canReview && mc.review_status === "Pending" && (
                <div className="flex justify-end gap-2 pt-2">
                  <button
                    onClick={() => reviewMutation.mutate({ id: mc.id, decision: "Rejected" })}
                    className="flex items-center gap-1 px-3 py-1.5 rounded-lg border border-rose-300 text-rose-700 hover:bg-rose-50 text-xs font-medium"
                  >
                    <X className="w-3.5 h-3.5" /> Reject
                  </button>
                  <button
                    onClick={() => reviewMutation.mutate({ id: mc.id, decision: "Approved" })}
                    className="flex items-center gap-1 px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-medium"
                  >
                    <Check className="w-3.5 h-3.5" /> Approve & Merge
                  </button>
                </div>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
}
