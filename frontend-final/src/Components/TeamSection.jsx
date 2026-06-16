const TEAM = [
  { id: "22024119-189", name: "Ch Muhammad Ali",        role: "Frontend Developer", img: "/team/ali.jpg",    grad: "from-blue-500 to-indigo-500" },
  { id: "22024119-188", name: "Malik Rajab Nasir Awan", role: "Backend Developer",  img: "/team/rajab.jpg",  grad: "from-violet-500 to-fuchsia-500" },
  { id: "22024119-153", name: "Ch Haseeb Afzal Piyara", role: "Model Training",     img: "/team/haseeb.jpg", grad: "from-amber-500 to-orange-500" },
];

const initials = (name) =>
  name.split(" ").filter(Boolean).slice(0, 2).map((w) => w[0]).join("").toUpperCase();

export default function TeamSection() {
  return (
    <section className="relative overflow-hidden py-20 px-6 bg-gradient-to-br from-slate-900 via-slate-950 to-slate-900">
      <div className="pointer-events-none absolute -top-24 -left-24 w-72 h-72 bg-blue-500/20 rounded-full blur-[120px]" />
      <div className="pointer-events-none absolute -bottom-24 -right-24 w-72 h-72 bg-amber-400/10 rounded-full blur-[120px]" />

      <div className="relative max-w-6xl mx-auto text-center">
        <span className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-white/10 text-amber-300 text-xs font-semibold tracking-wide uppercase">
          ★ Meet the Team
        </span>
        <h2 className="mt-4 text-3xl md:text-4xl font-extrabold text-white">The People Behind VLPR-TVD</h2>
        <p className="mt-3 text-slate-300 text-sm">Final Year Project · Department of Computer Science · University of Gujrat</p>

        <div className="mt-12 grid gap-8 sm:grid-cols-2 lg:grid-cols-3">
          {TEAM.map((m) => (
            <div
              key={m.id}
              className="group relative rounded-3xl border border-white/10 bg-white/5 backdrop-blur-sm p-8 shadow-xl hover:bg-white/[0.08] hover:-translate-y-1.5 transition duration-300"
            >
              <div className={`pointer-events-none absolute inset-0 rounded-3xl bg-gradient-to-br ${m.grad} opacity-0 group-hover:opacity-10 transition`} />

              <div className="relative">
                <div className={`mx-auto w-28 h-28 rounded-full p-1 bg-gradient-to-br ${m.grad} shadow-lg`}>
                  <div className="w-full h-full rounded-full overflow-hidden bg-slate-800 grid place-items-center">
                    <img
                      src={m.img}
                      alt={m.name}
                      className="w-full h-full object-cover"
                      onError={(e) => {
                        e.currentTarget.style.display = "none";
                        e.currentTarget.nextElementSibling.style.display = "flex";
                      }}
                    />
                    <span className="w-full h-full hidden items-center justify-center text-2xl font-bold text-slate-300">
                      {initials(m.name)}
                    </span>
                  </div>
                </div>

                <h3 className="mt-5 text-lg font-bold text-white">{m.name}</h3>
                <span className={`mt-2 inline-block rounded-full bg-gradient-to-r ${m.grad} px-3 py-1 text-xs font-semibold text-white shadow`}>
                  {m.role}
                </span>
                <p className="mt-3 plate text-sm text-slate-400">{m.id}</p>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}