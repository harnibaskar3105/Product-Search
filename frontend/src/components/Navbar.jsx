import { LogOut, Search } from "lucide-react";
import { Link, NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = async () => {
    await logout();
    navigate("/login", { replace: true });
  };

  return (
    <header className="border-b border-stone-200 bg-white">
      <div className="mx-auto flex min-h-16 w-full max-w-7xl flex-wrap items-center justify-between gap-3 px-4 py-3 sm:px-6 lg:px-8">
        <Link to="/dashboard" className="flex items-center gap-3">
          <span className="flex h-10 w-10 items-center justify-center rounded-md bg-teal-700 text-white">
            <Search size={20} aria-hidden="true" />
          </span>
          <span>
            <span className="block text-base font-bold text-slate-950">Rivyou</span>
            <span className="block text-xs font-medium text-slate-500">Product search</span>
          </span>
        </Link>

        <nav className="flex items-center gap-2 sm:gap-4">
          <NavLink
            to="/dashboard"
            className={({ isActive }) =>
              `rounded-md px-3 py-2 text-sm font-semibold ${
                isActive ? "bg-stone-100 text-teal-800" : "text-slate-600 hover:text-slate-950"
              }`
            }
          >
            Dashboard
          </NavLink>
          {user?.username && <span className="hidden text-sm text-slate-500 sm:inline">{user.username}</span>}
          <button type="button" onClick={handleLogout} className="btn-secondary" title="Logout">
            <LogOut size={16} aria-hidden="true" />
            <span className="hidden sm:inline">Logout</span>
          </button>
        </nav>
      </div>
    </header>
  );
}
