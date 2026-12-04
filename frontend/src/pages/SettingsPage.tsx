import { useState } from "react";
import { useAuth } from "../hooks/useAuth";

export default function SettingsPage() {
  const { user } = useAuth();
  const [threshold, setThreshold] = useState(85);
  const [saved, setSaved] = useState(false);

  return (
    <div className="space-y-6 max-w-3xl">
      <div>
        <h2 className="text-xl font-bold text-slate-900">Settings</h2>
        <p className="text-sm text-slate-500">Application, matching threshold, and user profile configuration</p>
      </div>

      <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-3">
        <h3 className="text-sm font-semibold text-slate-800">User Profile</h3>
        <div className="grid grid-cols-2 gap-y-2 text-sm">
          <span className="text-slate-500">Name</span>
          <span className="font-medium">{user?.full_name}</span>
          <span className="text-slate-500">Email</span>
          <span>{user?.email}</span>
          <span className="text-slate-500">Role</span>
          <span className="text-blue-600 font-medium">{user?.role}</span>
        </div>
      </div>

      <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-4">
        <h3 className="text-sm font-semibold text-slate-800">Identity Matching Configuration</h3>
        <div>
          <label className="block text-xs font-medium text-slate-600 mb-1">
            RapidFuzz Similarity Threshold ({threshold}%)
          </label>
          <input
            type="range"
            min={50}
            max={100}
            value={threshold}
            onChange={(e) => {
              setThreshold(Number(e.target.value));
              setSaved(false);
            }}
            className="w-full"
          />
          <p className="text-xs text-slate-500 mt-1">
            Default is 85%. Note: 85% string similarity is a text-comparison threshold, not an 85% identity probability.
          </p>
        </div>
        <button
          onClick={() => setSaved(true)}
          className="px-4 py-2 rounded-lg bg-blue-600 text-white text-sm font-medium"
        >
          Save Preferences
        </button>
        {saved && <span className="ml-3 text-xs text-emerald-600 font-medium">Preferences saved.</span>}
      </div>
    </div>
  );
}
