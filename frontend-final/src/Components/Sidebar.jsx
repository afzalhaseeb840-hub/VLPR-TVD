import { NavLink, useNavigate } from "react-router-dom";
import { logout, getUser } from "../api";
import { LayoutDashboard, Video, ScanSearch, ListChecks, Images, LogOut } from "lucide-react";

const NAV = [
  { to: "/dashboard", label: "Dashboard", Icon: LayoutDashboard },
  { to: "/live-monitoring", label: "Live Monitoring", Icon: Video },
  { to: "/violation-detection", label: "Violation Detection", Icon: ScanSearch },
  { to: "/violation-records", label: "Violation Records", Icon: ListChecks },
  { to: "/evidence", label: "Evidence Management", Icon: Images },
];

export default function Sidebar() {
  const navigate = useNavigate();
  const user = getUser();

  const onLogout = () => {
    if (!window.confirm("Are you sure you want to logout?")) return;
    logout();
    navigate("/login");
  };

  return (
    <aside className="w-64 shrink-0 bg-gradient-to-b from-slate-900 via-slate-900 to-slate-950 text-slate-200 min-h-screen flex flex-col border-r border-white/5">
      <div className="px-5 py-5 border-b border-white/5">
        <NavLink to="/dashboard" className="flex items-center">
          <img src="/logo.png" alt="VLPR-TVD" className="h-10 w-auto" />
        </NavLink>
      </div>

      <nav className="flex-1 px-3 py-4 space-y-1">
        {NAV.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            end
            className={({ isActive }) =>
              [
                "flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-colors",
                isActive
                  ? "bg-blue-600 text-white font-semibold shadow-lg shadow-blue-600/30"
                  : "text-slate-300 hover:bg-white/5 hover:text-white",
              ].join(" ")
            }
          >
            <item.Icon className="w-[18px] h-[18px]" />
            <span>{item.label}</span>
          </NavLink>
        ))}
      </nav>

      <div className="p-3 border-t border-white/5">
        <div className="rounded-lg bg-white/5 px-3 py-2.5">
          <p className="text-[11px] text-slate-400">Signed in as</p>
          <p className="text-slate-100 font-semibold truncate text-sm">
            {user?.username || "admin"}
          </p>
        </div>
        <button
          onClick={onLogout}
          className="w-full mt-2 flex items-center justify-center gap-2 px-3 py-2.5 rounded-lg bg-white/5 hover:bg-red-600 text-sm font-medium transition-colors"
        >
          <LogOut className="w-4 h-4" /> Logout
        </button>
      </div>
    </aside>
  );
}