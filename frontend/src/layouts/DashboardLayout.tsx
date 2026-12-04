import { NavLink, Outlet, useNavigate } from "react-router-dom";
import {
  LayoutDashboard,
  Users,
  UploadCloud,
  GitMerge,
  ShieldCheck,
  CreditCard,
  CheckCircle2,
  History,
  Settings,
  LogOut,
  Database,
} from "lucide-react";
import { useAuth } from "../hooks/useAuth";

const navItems = [
  { to: "/", label: "Overview", icon: LayoutDashboard },
  { to: "/customers", label: "Customer Directory", icon: Users },
  { to: "/ingestion", label: "Data Ingestion", icon: UploadCloud },
  { to: "/matching", label: "Identity Matching", icon: GitMerge },
  { to: "/golden-records", label: "Golden Records", icon: ShieldCheck },
  { to: "/transactions", label: "Transactions", icon: CreditCard },
  { to: "/data-quality", label: "Data Quality", icon: CheckCircle2 },
  { to: "/audit-history", label: "Audit History", icon: History },
  { to: "/settings", label: "Settings", icon: Settings },
];

export default function DashboardLayout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <div className="min-h-screen flex bg-slate-50 text-slate-900">
      {/* Sidebar */}
      <aside className="w-64 bg-slate-900 text-slate-100 flex flex-col shrink-0">
        <div className="h-16 px-6 flex items-center gap-3 border-b border-slate-800">
          <div className="w-8 h-8 rounded-lg bg-blue-600 flex items-center justify-center">
            <Database className="w-5 h-5 text-white" />
          </div>
          <div>
            <div className="font-semibold text-sm tracking-tight">Customer 360</div>
            <div className="text-[11px] text-slate-400">Banking MDM Platform</div>
          </div>
        </div>

        <nav className="flex-1 p-3 space-y-1 overflow-y-auto">
          {navItems.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.to === "/"}
                className={({ isActive }) =>
                  `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                    isActive
                      ? "bg-blue-600 text-white"
                      : "text-slate-300 hover:bg-slate-800 hover:text-white"
                  }`
                }
              >
                <Icon className="w-4 h-4 shrink-0" />
                <span>{item.label}</span>
              </NavLink>
            );
          })}
        </nav>

        <div className="p-4 border-t border-slate-800">
          <div className="text-xs text-slate-400 truncate">{user?.full_name}</div>
          <div className="text-[11px] text-blue-400 font-medium mb-3">{user?.role}</div>
          <button
            onClick={handleLogout}
            className="w-full flex items-center justify-center gap-2 px-3 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs font-medium text-slate-200 transition-colors"
          >
            <LogOut className="w-3.5 h-3.5" />
            Sign Out
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 min-w-0 flex flex-col">
        <header className="h-16 bg-white border-b border-slate-200 px-8 flex items-center justify-between">
          <h1 className="text-base font-semibold text-slate-800">
            Enterprise Customer Data Integration & Master Data Management
          </h1>
          <div className="text-xs text-slate-500">
            Signed in as <span className="font-medium text-slate-700">{user?.email}</span>
          </div>
        </header>
        <div className="flex-1 p-8 overflow-y-auto">
          <Outlet />
        </div>
      </main>
    </div>
  );
}
