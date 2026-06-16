import { Target, ScanLine, ShieldCheck, FileCheck2 } from "lucide-react";

const BENEFITS = [
  { icon: ScanLine,    title: "Scalable Coverage",  desc: "AI watches every junction the cameras can see — without needing an officer at each one." },
  { icon: FileCheck2,  title: "Auditable Evidence", desc: "Each case carries a timestamped snapshot and a full status history for accountability." },
  { icon: ShieldCheck, title: "Privacy by Design",  desc: "Detection focuses on vehicles and plates, with a human reviewer accountable for every challan." },
];

const TEAM = [
  { name: "Ch Muhammad Ali",        role: "Frontend Developer", id: "22024119-189", img: "/team/ali.jpg",    grad: "from-blue-500 to-indigo-500" },
  { name: "Malik Rajab Nasir Awan", role: "Backend Developer",  id: "22024119-188", img: "/team/rajab.jpg",  grad: "from-violet-500 to-fuchsia-500" },
  { name: "Ch Haseeb Afzal Piyara", role: "Model Training",     id: "22024119-153", img: "/team/haseeb.jpg", grad: "from-amber-500 to-orange-500" },
];

const initials = (name) =>
  name.split(" ").filter(Boolean).slice(0, 2).map((w) => w[0]).join("").toUpperCase();

export default function About() {
  return (
    <div className="bg-slate-50">
      <div className="mx-auto max-w-6xl px-6 py-16 fade-in">
        {/* Mission */}
        <div className="flex flex-col items-center text-center">
          <div className="mb-4 flex h-14 w-14 items-center justify-center rounded-2xl bg-blue-600 text-white">
            <Target className="h-7 w-7" />
          </div>
          <h1 className="text-4xl font-extrabold text-slate-900">Our Mission</h1>
          <p className="mt-4 max-w-3xl text-slate-600 leading-relaxed">
            VLPR-TVD exists to automate the detection, documentation, and processing of
            traffic violations. By combining license-plate recognition with camera-based
            e-challan technology, we make roads safer while keeping a trained human
            reviewer accountable for every penalty notice.
          </p>
        </div>

        {/* Benefits */}
        <div className="mt-12 grid gap-6 md:grid-cols-3">
          {BENEFITS.map((b) => (
            <div key={b.title} className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
              <div className="mb-3 flex h-11 w-11 items-center justify-center rounded-xl bg-amber-50 text-amber-600">
                <b.icon className="h-5 w-5" />
              </div>
              <h3 className="font-bold text-slate-900">{b.title}</h3>
              <p className="mt-2 text-sm text-slate-600">{b.desc}</p>
            </div>
          ))}
        </div>

        {/* Team */}
        <div className="mt-16 text-center">
          <span className="inline-flex items-center gap-2 rounded-full bg-slate-900 px-4 py-1.5 text-xs font-semibold uppercase tracking-wide text-amber-400">
            ★ Meet the Team
          </span>
          <h2 className="mt-4 text-3xl font-extrabold text-slate-900">The People Behind VLPR-TVD</h2>
          <p className="mt-2 text-sm text-slate-500">Final Year Project · Department of Computer Science · University of Gujrat</p>
        </div>

        <div className="mt-10 grid gap-8 sm:grid-cols-2 lg:grid-cols-3">
          {TEAM.map((m) => (
            <div key={m.id} className="group rounded-2xl border border-slate-200 bg-white p-8 text-center shadow-sm hover:shadow-xl hover:-translate-y-1 transition">
              <div className={`mx-auto w-32 h-32 rounded-full p-1 bg-gradient-to-br ${m.grad}`}>
                <div className="w-full h-full rounded-full overflow-hidden bg-slate-100 grid place-items-center">
                  <img
                    src={m.img}
                    alt={m.name}
                    className="w-full h-full object-cover"
                    onError={(e) => {
                      e.currentTarget.style.display = "none";
                      e.currentTarget.nextElementSibling.style.display = "flex";
                    }}
                  />
                  <span className="w-full h-full hidden items-center justify-center text-3xl font-bold text-slate-400">
                    {initials(m.name)}
                  </span>
                </div>
              </div>
              <h3 className="mt-5 text-lg font-bold text-slate-900">{m.name}</h3>
              <span className={`mt-2 inline-block rounded-full bg-gradient-to-r ${m.grad} px-3 py-1 text-xs font-semibold text-white`}>
                {m.role}
              </span>
              <p className="mt-3 plate text-sm text-slate-500">{m.id}</p>
            </div>
          ))}
        </div>

        {/* e-challan callout */}
        <div className="mt-16 rounded-2xl border border-blue-200 bg-blue-50 p-8">
          <h2 className="text-2xl font-bold text-slate-900">Camera-based e-challan</h2>
          <p className="mt-3 text-slate-700 leading-relaxed">
            Traditional enforcement is reactive and resource-limited. A camera-based
            e-challan system shifts enforcement to a proactive, evidence-first model:
            violations are detected automatically, captured with photographic proof, and
            only finalized once a human officer confirms the evidence. Completed cases are
            structured to connect to e-challan and email gateways.
          </p>
        </div>
      </div>
    </div>
  );
}