import { useEffect, useState } from "react";
import { useNavigate, Navigate } from "react-router-dom";
import { api, getUser, isAuthenticated, logout } from "../api";

export default function MyChallans() {
  const navigate = useNavigate();
  const user = getUser();
  const [challans, setChallans] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  if (!isAuthenticated()) {
    return <Navigate to="/login" replace />;
  }

  useEffect(() => {
    let active = true;
    (async () => {
      try {
        const res = await api("/violations/");
        const data = await res.json().catch(() => []);
        if (!res.ok) throw new Error(data.detail || "Failed to load your challans");
        const list = Array.isArray(data) ? data : data.results || [];
        if (active) setChallans(list);
      } catch (err) {
        if (active) setError(err.message);
      } finally {
        if (active) setLoading(false);
      }
    })();
    return () => { active = false; };
  }, []);

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  const statusColor = (s) =>
    ({
      completed: "bg-green-100 text-green-700",
      reviewed: "bg-blue-100 text-blue-700",
      stored: "bg-amber-100 text-amber-700",
      rejected: "bg-red-100 text-red-700",
    }[s] || "bg-slate-100 text-slate-700");

  const pretty = (s) => (s ? s.replace(/_/g, " ") : "");

  return (
    <section className="min-h-screen bg-slate-50 px-6 py-10">
      <div className="max-w-4xl mx-auto">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-2xl font-bold text-slate-900">My Challans</h1>
            <p className="text-slate-600 text-sm mt-1">Signed in as {user?.email}</p>
          </div>
          <button
            onClick={handleLogout}
            className="px-4 py-2 text-sm font-medium text-slate-700 border border-slate-300 rounded-lg hover:bg-slate-100"
          >
            Log out
          </button>
        </div>

        {loading && <p className="text-slate-500">Loading your challans...</p>}
        {error && (
          <div className="text-sm text-red-600 bg-red-50 border border-red-200 rounded px-3 py-2">
            {error}
          </div>
        )}

        {!loading && !error && challans.length === 0 && (
          <div className="bg-white border border-slate-200 rounded-xl p-10 text-center text-slate-500">
            You have no traffic challans. Drive safe!
          </div>
        )}

        <div className="space-y-4">
          {challans.map((c) => (
            <div key={c.id} className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-xs text-slate-500">
                    Challan #VLPR-{String(c.id).padStart(6, "0")}
                  </p>
                  <h3 className="text-lg font-semibold text-slate-900">{c.vehicle_plate}</h3>
                </div>
                <span className={`text-xs font-medium px-2.5 py-1 rounded-full ${statusColor(c.status)}`}>
                  {c.status}
                </span>
              </div>
              <div className="grid grid-cols-2 gap-3 mt-4 text-sm">
                <div><span className="text-slate-500">Violation:</span> <span className="font-medium text-slate-800 capitalize">{pretty(c.violation_type)}</span></div>
                <div><span className="text-slate-500">Fine:</span> <span className="font-medium text-slate-800">Rs. {c.fine_amount}</span></div>
                <div><span className="text-slate-500">Location:</span> <span className="font-medium text-slate-800">{c.location || "N/A"}</span></div>
                <div><span className="text-slate-500">Date:</span> <span className="font-medium text-slate-800">{new Date(c.created_at).toLocaleString()}</span></div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}