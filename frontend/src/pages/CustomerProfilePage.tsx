import { useState } from "react";
import { useParams, Link } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ArrowLeft, Edit3, Save, X } from "lucide-react";
import { api } from "../services/api";
import { CustomerDetail } from "../types";
import { useAuth } from "../hooks/useAuth";

export default function CustomerProfilePage() {
  const { id } = useParams();
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const [tab, setTab] = useState<"overview" | "sources" | "products" | "transactions" | "audit">("overview");
  const [editing, setEditing] = useState(false);
  const [form, setForm] = useState({ full_name: "", email: "", phone: "", address: "", reason: "" });

  const { data: customer, isLoading } = useQuery<CustomerDetail>({
    queryKey: ["customer", id],
    queryFn: async () => (await api.get(`/customers/${id}`)).data,
  });

  const updateMutation = useMutation({
    mutationFn: async (payload: typeof form) => (await api.put(`/customers/${id}`, payload)).data,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["customer", id] });
      setEditing(false);
    },
  });

  if (isLoading || !customer) {
    return <div className="text-sm text-slate-500">Loading Customer 360 profile...</div>;
  }

  const canEdit = user?.role === "Admin" || user?.role === "Reviewer";

  const startEdit = () => {
    setForm({
      full_name: customer.full_name,
      email: customer.email || "",
      phone: customer.phone || "",
      address: customer.address || "",
      reason: "Manual correction via Customer 360",
    });
    setEditing(true);
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <Link to="/customers" className="p-2 rounded-lg border border-slate-200 bg-white hover:bg-slate-50">
            <ArrowLeft className="w-4 h-4 text-slate-600" />
          </Link>
          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-xl font-bold text-slate-900">{customer.full_name}</h2>
              <span className="px-2.5 py-0.5 text-xs font-mono font-semibold rounded-full bg-blue-50 text-blue-700">
                {customer.golden_record_id}
              </span>
            </div>
            <p className="text-xs text-slate-500">Unified Golden Record Profile</p>
          </div>
        </div>

        {canEdit && !editing && (
          <button
            onClick={startEdit}
            className="flex items-center gap-2 px-4 py-2 rounded-lg bg-blue-600 hover:bg-blue-700 text-white text-sm font-medium"
          >
            <Edit3 className="w-4 h-4" /> Manual Correction
          </button>
        )}
      </div>

      {/* Edit Modal / Inline Form */}
      {editing && (
        <div className="bg-white rounded-xl border border-blue-200 p-5 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-semibold text-slate-800">Manual Customer Correction (Audited)</h3>
            <button onClick={() => setEditing(false)} className="text-slate-400 hover:text-slate-600">
              <X className="w-4 h-4" />
            </button>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-medium text-slate-600 mb-1">Full Name</label>
              <input
                value={form.full_name}
                onChange={(e) => setForm({ ...form, full_name: e.target.value })}
                className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-600 mb-1">Email</label>
              <input
                value={form.email}
                onChange={(e) => setForm({ ...form, email: e.target.value })}
                className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-600 mb-1">Phone</label>
              <input
                value={form.phone}
                onChange={(e) => setForm({ ...form, phone: e.target.value })}
                className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-600 mb-1">Address</label>
              <input
                value={form.address}
                onChange={(e) => setForm({ ...form, address: e.target.value })}
                className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
              />
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-600 mb-1">Reason for Change</label>
            <input
              value={form.reason}
              onChange={(e) => setForm({ ...form, reason: e.target.value })}
              className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
            />
          </div>
          <div className="flex justify-end gap-2">
            <button onClick={() => setEditing(false)} className="px-4 py-2 rounded-lg border border-slate-300 text-sm">
              Cancel
            </button>
            <button
              onClick={() => updateMutation.mutate(form)}
              disabled={updateMutation.isPending}
              className="flex items-center gap-2 px-4 py-2 rounded-lg bg-blue-600 text-white text-sm font-medium"
            >
              <Save className="w-4 h-4" /> Save Changes
            </button>
          </div>
        </div>
      )}

      {/* Tabs */}
      <div className="border-b border-slate-200 flex gap-6 text-sm font-medium">
        {[
          { key: "overview", label: "Personal & Contact" },
          { key: "sources", label: `Source Mappings (${customer.source_mappings.length})` },
          { key: "products", label: `Banking Products (${customer.products.length})` },
          { key: "transactions", label: `Transactions (${customer.transactions.length})` },
          { key: "audit", label: `Audit History (${customer.audit_history.length})` },
        ].map((t) => (
          <button
            key={t.key}
            onClick={() => setTab(t.key as typeof tab)}
            className={`pb-3 border-b-2 transition-colors ${
              tab === t.key ? "border-blue-600 text-blue-600" : "border-transparent text-slate-500 hover:text-slate-800"
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      {/* Tab Content */}
      {tab === "overview" && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-3">
            <h3 className="text-sm font-semibold text-slate-800">Personal & Contact Information</h3>
            <div className="grid grid-cols-2 gap-y-2 text-sm">
              <span className="text-slate-500">Golden Record ID</span>
              <span className="font-mono font-medium">{customer.golden_record_id}</span>
              <span className="text-slate-500">Full Name</span>
              <span className="font-medium">{customer.full_name}</span>
              <span className="text-slate-500">Email</span>
              <span>{customer.email || "—"}</span>
              <span className="text-slate-500">Phone</span>
              <span className="font-mono">{customer.phone || "—"}</span>
              <span className="text-slate-500">Address</span>
              <span>{customer.address || "—"}</span>
              <span className="text-slate-500">Date of Birth</span>
              <span>{customer.date_of_birth || "—"}</span>
              <span className="text-slate-500">Status</span>
              <span className="text-emerald-700 font-medium">{customer.status}</span>
            </div>
          </div>

          <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-3">
            <h3 className="text-sm font-semibold text-slate-800">Survivorship & Data Quality</h3>
            {customer.survivorship_metadata ? (
              <div className="space-y-1.5 text-sm">
                {Object.entries(customer.survivorship_metadata).map(([field, src]) => (
                  <div key={field} className="flex justify-between">
                    <span className="text-slate-500 capitalize">{field.replace("_", " ")}</span>
                    <span className="px-2 py-0.5 text-xs rounded bg-slate-100 text-slate-700">{src || "N/A"}</span>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-sm text-slate-500">No survivorship metadata recorded.</p>
            )}
          </div>
        </div>
      )}

      {tab === "sources" && (
        <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
          <table className="w-full text-sm text-left">
            <thead className="bg-slate-50 border-b border-slate-200 text-xs uppercase text-slate-500">
              <tr>
                <th className="px-4 py-3">Source System</th>
                <th className="px-4 py-3">Source Customer ID</th>
                <th className="px-4 py-3">Match Confidence</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {customer.source_mappings.map((m) => (
                <tr key={m.id}>
                  <td className="px-4 py-3 font-medium">{m.source_system}</td>
                  <td className="px-4 py-3 font-mono text-blue-600">{m.source_customer_id}</td>
                  <td className="px-4 py-3">{m.match_confidence}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {tab === "products" && (
        <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
          <table className="w-full text-sm text-left">
            <thead className="bg-slate-50 border-b border-slate-200 text-xs uppercase text-slate-500">
              <tr>
                <th className="px-4 py-3">Source System</th>
                <th className="px-4 py-3">Type</th>
                <th className="px-4 py-3">Product Name</th>
                <th className="px-4 py-3">Identifier</th>
                <th className="px-4 py-3">Amount</th>
                <th className="px-4 py-3">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {customer.products.map((p) => (
                <tr key={p.id}>
                  <td className="px-4 py-3">{p.source_system}</td>
                  <td className="px-4 py-3 font-medium">{p.product_type}</td>
                  <td className="px-4 py-3">{p.product_name || "—"}</td>
                  <td className="px-4 py-3 font-mono">{p.product_identifier || "—"}</td>
                  <td className="px-4 py-3">{p.amount ? `₹${p.amount.toLocaleString()}` : "—"}</td>
                  <td className="px-4 py-3">{p.status}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {tab === "transactions" && (
        <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
          <table className="w-full text-sm text-left">
            <thead className="bg-slate-50 border-b border-slate-200 text-xs uppercase text-slate-500">
              <tr>
                <th className="px-4 py-3">Transaction ID</th>
                <th className="px-4 py-3">Date</th>
                <th className="px-4 py-3">Type</th>
                <th className="px-4 py-3">Merchant</th>
                <th className="px-4 py-3">Amount</th>
                <th className="px-4 py-3">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {customer.transactions.map((tx) => (
                <tr key={tx.id}>
                  <td className="px-4 py-3 font-mono">{tx.transaction_id}</td>
                  <td className="px-4 py-3">{tx.transaction_date}</td>
                  <td className="px-4 py-3">{tx.transaction_type}</td>
                  <td className="px-4 py-3">{tx.merchant || "—"}</td>
                  <td className="px-4 py-3 font-medium">₹{tx.amount.toLocaleString()}</td>
                  <td className="px-4 py-3">{tx.status}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {tab === "audit" && (
        <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
          <table className="w-full text-sm text-left">
            <thead className="bg-slate-50 border-b border-slate-200 text-xs uppercase text-slate-500">
              <tr>
                <th className="px-4 py-3">Field Changed</th>
                <th className="px-4 py-3">Previous Value</th>
                <th className="px-4 py-3">New Value</th>
                <th className="px-4 py-3">Changed By</th>
                <th className="px-4 py-3">Timestamp</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {customer.audit_history.length === 0 ? (
                <tr>
                  <td colSpan={5} className="px-4 py-6 text-center text-slate-500">
                    No manual changes recorded for this customer.
                  </td>
                </tr>
              ) : (
                customer.audit_history.map((a) => (
                  <tr key={a.id}>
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
      )}
    </div>
  );
}
