import { Link } from "react-router-dom";
import { ScanLine, AlertTriangle, ArrowRight, Camera, Cpu, ShieldCheck, Network } from "lucide-react";
import TeamSection from "../Components/TeamSection";

const CAPS = [
  { icon: ScanLine,    title: "Automatic License Plate Recognition", desc: "Reads and logs plate numbers from live or recorded camera feeds." },
  { icon: Camera,      title: "Real-Time Violation Detection",       desc: "Flags over-speeding, red-light breaches, and illegal parking as they happen." },
  { icon: Cpu,         title: "AI & Computer Vision Analysis",       desc: "Deep-learning models analyze each frame for accurate, automated detection." },
  { icon: ShieldCheck, title: "Secure Role-Based Dashboard",         desc: "Separate admin and user access with a full review-to-challan workflow." },
  { icon: Network,     title: "Scalable for Law Enforcement",        desc: "Built to extend across multiple cameras and junctions." },
];

export default function Home() {
  return (
    <>
      {/* HERO */}
      <section className="relative overflow-hidden bg-gradient-to-b from-slate-900 via-slate-950 to-slate-900">
        <div className="pointer-events-none absolute top-[-140px] left-1/2 -translate-x-1/2 w-[600px] h-[600px] bg-blue-600/20 rounded-full blur-[160px]" />
        <div className="pointer-events-none absolute bottom-[-120px] right-[-120px] w-[420px] h-[420px] bg-amber-400/10 rounded-full blur-[140px]" />

        <div className="relative max-w-4xl mx-auto px-6 py-24 text-center">
          {/* logo */}
          <div className="flex items-center justify-center gap-3">
            <div className="grid place-items-center w-14 h-14 rounded-2xl bg-gradient-to-br from-blue-500 to-blue-700 shadow-lg shadow-blue-500/30">
              <ScanLine className="w-7 h-7 text-white" />
            </div>
            <div className="text-left">
              <p className="text-xl font-extrabold text-white leading-none">
                VLPR<span className="text-amber-400">-TVD</span>
              </p>
              <p className="text-[11px] tracking-widest text-slate-400 uppercase">Traffic Intelligence</p>
            </div>
          </div>

          {/* badge */}
          <span className="mt-6 inline-flex items-center gap-2 px-4 py-1.5 rounded-full border border-amber-400/40 bg-amber-400/10 text-amber-300 text-sm font-semibold">
            <AlertTriangle className="w-4 h-4" /> AI-Powered Traffic Enforcement
          </span>

          {/* heading */}
          <h1 className="mt-8 text-4xl md:text-6xl font-extrabold text-white leading-tight">
            Detect violations. Recognize plates.{" "}
            <span className="text-amber-400">Enforce in real time.</span>
          </h1>

          {/* subtitle */}
          <p className="mt-6 max-w-2xl mx-auto text-slate-300 text-lg leading-relaxed">
            VLPR-TVD automatically detects traffic violations, recognizes the offending
            license plate, and preserves photographic evidence through an auditable
            review-to-challan workflow.
          </p>

          {/* buttons */}
          <div className="mt-9 flex flex-wrap items-center justify-center gap-4">
            <Link to="/login"
              className="inline-flex items-center gap-2 px-7 py-3.5 rounded-lg bg-blue-600 hover:bg-blue-500 text-white font-semibold shadow-lg shadow-blue-600/30 transition">
              Login <ArrowRight className="w-4 h-4" />
            </Link>
            <Link to="/about"
              className="px-7 py-3.5 rounded-lg border border-slate-600 text-slate-100 font-semibold hover:bg-white/5 transition">
              How It Works
            </Link>
          </div>

          {/* stats */}
          <div className="mt-14 grid grid-cols-3 gap-6 max-w-lg mx-auto">
            {[
              { n: "98%",  l: "Detection Accuracy" },
              { n: "24/7", l: "Real-Time Monitoring" },
              { n: "100%", l: "Evidence Logged" },
            ].map((s) => (
              <div key={s.l}>
                <p className="text-3xl md:text-4xl font-extrabold text-amber-400">{s.n}</p>
                <p className="mt-1 text-xs text-slate-400">{s.l}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CORE CAPABILITIES */}
      <section className="bg-slate-50 py-20 px-6">
        <div className="max-w-6xl mx-auto">
          <div className="text-center">
            <h2 className="text-3xl md:text-4xl font-extrabold text-slate-900">Core Capabilities</h2>
            <p className="mt-3 text-slate-600">Everything the system does, end to end.</p>
          </div>
          <div className="mt-12 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {CAPS.map((c) => (
              <div key={c.title} className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm hover:shadow-md transition">
                <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-blue-50 text-blue-600">
                  <c.icon className="h-5 w-5" />
                </div>
                <h3 className="mt-4 font-bold text-slate-900">{c.title}</h3>
                <p className="mt-2 text-sm text-slate-600">{c.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* TEAM */}
      <TeamSection />
    </>
  );
}