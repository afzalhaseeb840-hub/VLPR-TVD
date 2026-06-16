import { useState } from "react";
import { lookupChallan, mediaUrl } from "../api";
import { Search, FileText } from "lucide-react";

const inputCls =
  "w-full rounded-lg bg-white/5 border border-white/10 px-4 py-3 text-sm text-white placeholder-slate-400 focus:outline-none focus:border-fuchsia-400/60 focus:ring-2 focus:ring-fuchsia-500/20 transition";

const STATUS_STYLES = {
  stored: "bg-amber-500/15 text-amber-300 border-amber-400/30",
  reviewed: "bg-blue-500/15 text-blue-300 border-blue-400/30",
  completed: "bg-emerald-500/15 text-emerald-300 border-emerald-400/30",
  rejected: "bg-red-500/15 text-red-300 border-red-400/30",
};

export default function CheckChallan() {
  const [email, setEmail] = useState("");
  const [plate, setPlate] = useState("");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    setResult(null);
    setSubmitting(true);
    try {
      const data = await lookupChallan({
        email: email.trim().toLowerCase(),
        plate_number: plate.trim().toUpperCase(),
      });
      setResult(data);
    } catch (err) {
      setError(err.message || "No matching registered vehicle found.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <section className="relative overflow-hidden min-h-[calc(100vh-64px)] flex items-center justify-center px-6 py-16 bg-gradient-to-b from-slate-950 via-[#161333] to-slate-950">
      <div className="pointer-events-none absolute top-10 left-1/4 w-[400px] h-[400px] bg-blue-600/20 rounded-full blur-[150px]" />
      <div className="pointer-events-none absolute bottom-10 right-1/4 w-[400px] h-[400px] bg-fuchsia-600/20 rounded-full blur-[150px]" />

      <div className="relative w-full max-w-xl fade-in">
        <div className="flash-border shadow-2xl">
          <div className="flash-border-inner p-8">
            <div className="flex flex-col items-center text-center">
              <div className="grid place-items-center w-12 h-12 rounded-xl bg-gradient-to-br from-blue-500 to-blue-700 shadow-lg shadow-blue-500/30">
                <Search className="w-6 h-6 text-white" />
              </div>
              <h2 className="mt-3 text-2xl font-bold text-white">Check Your Challan</h2>
              <p className="mt-1 text-sm text-slate-400">
                Enter your registered email and plate number to view your violations.
              </p>
            </div>

            <form className="mt-6 space-y-4" onSubmit={submit}>
              <div>
                <label className="block text-sm font-medium text-slate-300 mb-1">Email</label>
                <input type="email" value={email} onChange={(e) => setEmail(e.target.value)}
                       placeholder="you@example.com" required className={inputCls} />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-300 mb-1">Plate Number</label>
                <input type="text" value={plate} onChange={(e) => setPlate(e.target.value)}
                       placeholder="ABC-123" required className={`${inputCls} uppercase`} />
              </div>

              {error && (
                <div className="text-sm text-red-300 bg-red-500/10 border border-red-400/30 rounded px-3 py-2">{error}</div>
              )}

              <button type="submit" disabled={submitting}
                className="flex w-full items-center justify-center gap-2 rounded-full bg-gradient-to-r from-blue-500 via-violet-500 to-fuchsia-500 py-3 font-semibold text-white shadow-lg shadow-fuchsia-500/30 hover:opacity-95 transition disabled:opacity-60">
                <Search className="h-4 w-4" /> {submitting ? "Checking..." : "Check Violations"}
              </button>
            </form>

            {result && (
              <div className="mt-6">
                <div className="text-sm text-slate-300">
                  Vehicle <b className="text-white">{result.owner.plate_number}</b> &middot;{" "}
                  {result.count} challan{result.count === 1 ? "" : "s"} found
                </div>
                <div className="mt-3 space-y-3 max-h-[360px] overflow-y-auto pr-1">
                  {result.count === 0 ? (
                    <div className="text-sm text-emerald-300 bg-emerald-500/10 border border-emerald-400/30 rounded px-3 py-3">
                      Good news — no violations on record. Drive safe!
                    </div>
                  ) : (
                    result.violations.map((v) => {
                      const img = v.evidence_url || (v.evidence && v.evidence[0]?.image_path);
                      const badge = STATUS_STYLES[v.status] || "bg-white/10 text-slate-300 border-white/20";
                      return (
                        <div key={v.id} className="rounded-xl border border-white/10 bg-white/5 p-4 flex gap-4">
                          {img ? (
                            <img src={mediaUrl(img)} alt="evidence"
                                 className="w-24 h-24 object-cover rounded-lg border border-white/10 flex-shrink-0" />
                          ) : (
                            <div className="w-24 h-24 grid place-items-center rounded-lg bg-white/5 border border-white/10 flex-shrink-0">
                              <FileText className="w-7 h-7 text-slate-500" />
                            </div>
                          )}
                          <div className="flex-1 min-w-0">
                            <div className="flex items-center justify-between gap-2">
                              <span className="font-bold text-white">VLPR-{String(v.id).padStart(6, "0")}</span>
                              <span className={`text-xs px-2 py-0.5 rounded-full border ${badge} capitalize`}>{v.status}</span>
                            </div>
                            <p className="mt-1 text-sm text-slate-300 capitalize">{(v.violation_type || "").replace(/_/g, " ")}</p>
                            <div className="mt-2 grid grid-cols-2 gap-x-4 gap-y-1 text-xs text-slate-400">
                              <span>Fine: <b className="text-slate-200">Rs. {v.fine_amount}</b></span>
                              <span>Location: {v.location || "N/A"}</span>
                              <span className="col-span-2">{new Date(v.created_at).toLocaleString()}</span>
                            </div>
                          </div>
                        </div>
                      );
                    })
                  )}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </section>
  );
}
