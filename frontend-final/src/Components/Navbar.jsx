import { NavLink } from "react-router-dom";
import { ScanLine } from "lucide-react";
import { isAuthenticated, getUser } from "../api";

export default function Navbar() {
  const authed = isAuthenticated();
  const user = getUser();
  const isStaff = !!user?.is_staff;

  const links = [
    { name: "Home", path: "/" },
    { name: "About", path: "/about" },
    { name: "Check Challan", path: "/check-challan" },
    { name: "Contact", path: "/contact" },
  ];

  return (
    <nav className="sticky top-0 z-50 bg-gradient-to-r from-slate-900 via-slate-800 to-slate-900 shadow-lg border-b border-white/5">
      <div className="max-w-7xl mx-auto px-6 py-3 flex items-center justify-between">
        {/* Logo (with flash sweep) */}
        <NavLink to="/" className="flex items-center gap-3">
          <span className="logo-flash grid place-items-center w-10 h-10 rounded-xl bg-gradient-to-br from-blue-500 to-blue-700 shadow-lg shadow-blue-500/30">
            <ScanLine className="w-5 h-5 text-white" />
          </span>
          <span className="leading-none">
            <span className="block text-base font-extrabold text-white">
              VLPR<span className="text-amber-400">-TVD</span>
            </span>
            <span className="block text-[10px] tracking-widest text-slate-400 uppercase">
              Traffic Intelligence
            </span>
          </span>
        </NavLink>

        {/* Center links */}
        <div className="hidden md:flex items-center gap-6 text-sm font-semibold text-slate-200">
          {links.map((item) => (
            <NavLink
              key={item.path}
              to={item.path}
              end={item.path === "/"}
              className={({ isActive }) =>
                isActive
                  ? "text-amber-400 border-b-2 border-amber-400 pb-1"
                  : "hover:text-amber-300 transition"
              }
            >
              {item.name}
            </NavLink>
          ))}
        </div>

        {/* Right side */}
        <div className="flex items-center gap-3">
          {authed ? (
            <NavLink
              to={isStaff ? "/dashboard" : "/my-challans"}
              className="px-4 py-2 rounded-lg bg-blue-600 hover:bg-blue-500 text-white text-sm font-semibold transition"
            >
              {isStaff ? "Go to Dashboard" : "My Challans"}
            </NavLink>
          ) : (
            <NavLink
              to="/login"
              className="px-4 py-2 rounded-lg bg-amber-500 hover:bg-amber-400 text-slate-900 text-sm font-bold transition"
            >
              Login
            </NavLink>
          )}
        </div>
      </div>
    </nav>
  );
}