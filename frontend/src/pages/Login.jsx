import { Search } from "lucide-react";
import { useState } from "react";
import { Link, Navigate, useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Login() {
  const { isAuthenticated, login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const redirectTo = location.state?.from?.pathname || "/dashboard";
  const [form, setForm] = useState({ username: "", password: "" });
  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  if (isAuthenticated) {
    return <Navigate to="/dashboard" replace />;
  }

  const handleChange = (event) => {
    setForm((current) => ({ ...current, [event.target.name]: event.target.value }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError("");
    setIsSubmitting(true);
    try {
      await login(form);
      navigate(redirectTo, { replace: true });
    } catch (loginError) {
      setError(loginError.message);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <main className="flex min-h-screen items-center justify-center bg-[#f6f7f4] px-4 py-10">
      <section className="w-full max-w-md">
        <div className="mb-7 text-center">
          <div className="mx-auto mb-4 flex h-12 w-12 items-center justify-center rounded-md bg-teal-700 text-white">
            <Search size={22} aria-hidden="true" />
          </div>
          <h1 className="text-3xl font-bold text-slate-950">Sign in to Rivyou</h1>
          <p className="mt-2 text-sm text-slate-600">Search ranked product data from your Django backend.</p>
        </div>

        <form onSubmit={handleSubmit} className="panel space-y-4 p-6">
          {error && <div className="rounded-md border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">{error}</div>}

          <label className="block">
            <span className="mb-1.5 block text-sm font-semibold text-slate-700">Username</span>
            <input className="input" name="username" value={form.username} onChange={handleChange} autoComplete="username" required />
          </label>

          <label className="block">
            <span className="mb-1.5 block text-sm font-semibold text-slate-700">Password</span>
            <input
              className="input"
              name="password"
              type="password"
              value={form.password}
              onChange={handleChange}
              autoComplete="current-password"
              required
            />
          </label>

          <button type="submit" disabled={isSubmitting} className="btn-primary w-full">
            {isSubmitting ? "Signing in..." : "Login"}
          </button>

          <p className="text-center text-sm text-slate-600">
            New to Rivyou?{" "}
            <Link to="/register" className="font-bold text-teal-800 hover:text-teal-900">
              Create an account
            </Link>
          </p>
        </form>
      </section>
    </main>
  );
}
