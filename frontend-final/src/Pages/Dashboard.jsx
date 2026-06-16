import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import AdminLayout from "../Components/AdminLayout";
import { api } from "../api";
import { AlertTriangle, Clock, Car, Video, ScanSearch, ListChecks, Images, ArrowRight } from "lucide-react";

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [err, setErr] = useState("");

  useEffect(() => {
    let cancelled = false;
    const load = async () => {
      try {
        const res = await api("/stats/");
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const data = await res.json();
        if (!cancelled) {
          setStats(data);
          setErr("");
        }
      } catch (e) {
        if (!cancelled) setErr(String(e.message || e));
      }
    };
    load();
    const id = setInterval(load, 10000);
    return () => {
      cancelled = true;
      clearInterval(id);
    };
  }, []);

  const byStatus = (s) =>
    (stats?.by_status || []).find((x) => x.status === s)?.count ?? 0;

  const cards = [
    { label: "Total Violations", value: stats?.violations_total ?? "—", color: "from-blue-500 to-indigo-600", Icon: AlertTriangle },
    { label: "Pending Review", value: byStatus("stored") + byStatus("detected"), color: "from-amber-500 to-orange-600", Icon: Clock },
    { label: "Tracked Vehicles", value: stats?.vehicles_total ?? "—", color: "from-emerald-500 to-teal-600", Icon: Car },
    { label: "Active Cameras", value: stats?.cameras_total ?? "—", color: "from-violet-500 to-purple-600", Icon: Video },
  ];

  return (
    <AdminLayout title="Dashboard" subtitle="Real-time traffic intelligence overview">
      {err && (
        <div className="mb-4 text-sm text-red-700 bg-red-50 border border-red-200 rounded-lg px-4 py-2">
          {err}
        </div>
      )}

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5 mb-8 fade-in">
        {cards.map((c, i) => (
          <div key={i} className="bg-white rounded-2xl p-5 shadow-sm border border-slate-200 relative overflow-hidden hover:shadow-md transition">
            <div className={`absolute -right-6 -top-6 w-24 h-24 rounded-full bg-gradient-to-br ${c.color} opacity-10`} />
            <div className="flex items-start justify-between relative">
              <div>
                <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider">{c.label}</p>
                <h3 className="mt-2 text-3xl font-extrabold text-slate-900">{c.value}</h3>
              </div>
              <div className={`w-11 h-11 rounded-xl bg-gradient-to-br ${c.color} text-white grid place-items-center shadow-md`}>
                <c.Icon className="w-5 h-5" />
              </div>
            </div>
          </div>
        ))}
      </div>

      <div className="grid lg:grid-cols-3 gap-6 mb-8">
        <div className="lg:col-span-2 bg-white rounded-2xl p-6 border border-slate-200 shadow-sm">
          <h2 className="text-base font-bold text-slate-900 mb-4">Violation Lifecycle</h2>
          <p className="text-xs text-slate-500 mb-5">Follows the state-chart: Detected → Stored → Reviewed → Completed</p>
          <div className="grid grid-cols-2 sm:grid-cols-5 gap-3">
            {[
              { key: "detected", label: "Detected", color: "bg-purple-100 text-purple-700" },
              { key: "stored", label: "Stored", color: "bg-amber-100 text-amber-700" },
              { key: "reviewed", label: "Reviewed", color: "bg-blue-100 text-blue-700" },
              { key: "completed", label: "Completed", color: "bg-emerald-100 text-emerald-700" },
              { key: "rejected", label: "Rejected", color: "bg-red-100 text-red-700" },
            ].map((s) => (
              <div key={s.key} className="text-center">
                <div className={`py-3 rounded-xl ${s.color}`}>
                  <div className="text-2xl font-extrabold">{byStatus(s.key)}</div>
                </div>
                <div className="text-[10px] uppercase tracking-wider text-slate-500 mt-1 font-semibold">{s.label}</div>
              </div>
            ))}
          </div>
        </div>

        <div className="bg-white rounded-2xl p-6 border border-slate-200 shadow-sm">
          <h2 className="text-base font-bold text-slate-900 mb-4">Quick Actions</h2>
          <div className="space-y-2">
            <QuickLink to="/live-monitoring" Icon={Video} text="Live Monitoring" />
            <QuickLink to="/violation-detection" Icon={ScanSearch} text="Start Detection" />
            <QuickLink to="/violation-records" Icon={ListChecks} text="View All Records" />
            <QuickLink to="/evidence" Icon={Images} text="Evidence Library" />
          </div>
        </div>
      </div>

      {stats?.recent?.length > 0 && (
        <div className="bg-white rounded-2xl p-6 border border-slate-200 shadow-sm">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base font-bold text-slate-900">Recent Alerts</h2>
            <Link to="/violation-records" className="inline-flex items-center gap-1 text-xs font-semibold text-blue-600 hover:underline">
              View all <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-xs font-semibold text-slate-500 uppercase tracking-wider border-b border-slate-100">
                  <th className="pb-2">#</th>
                  <th className="pb-2">Plate</th>
                  <th className="pb-2">Type</th>
                  <th className="pb-2">Status</th>
                  <th className="pb-2 text-right">Time</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-50">
                {stats.recent.map((v) => (
                  <tr key={v.id} className="hover:bg-slate-50">
                    <td className="py-3 font-mono text-xs text-slate-500">#{v.id}</td>
                    <td className="py-3 font-semibold plate">{v.plate}</td>
                    <td className="py-3 text-slate-600">{v.type}</td>
                    <td className="py-3"><StatusPill status={v.status} /></td>
                    <td className="py-3 text-right text-xs text-slate-500">{new Date(v.created_at).toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </AdminLayout>
  );
}

function QuickLink({ to, Icon, text }) {
  return (
    <Link to={to} className="flex items-center gap-3 px-3 py-2.5 rounded-xl border border-slate-200 hover:border-blue-500 hover:bg-blue-50 transition text-sm font-semibold text-slate-700">
      <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-blue-50 text-blue-600"><Icon className="w-4 h-4" /></span>
      {text}
    </Link>
  );
}

function StatusPill({ status }) {
  const map = {
    detected: "bg-purple-100 text-purple-700",
    stored: "bg-amber-100 text-amber-700",
    reviewed: "bg-blue-100 text-blue-700",
    completed: "bg-emerald-100 text-emerald-700",
    rejected: "bg-red-100 text-red-700",
  };
  return (
    <span className={`text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded ${map[status] || "bg-slate-100 text-slate-700"}`}>
      {status}
    </span>
  );
}