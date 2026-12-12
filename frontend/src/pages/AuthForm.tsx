import { useState, type FormEvent } from "react";
import { Link, Navigate, useNavigate } from "react-router-dom";
import { Logo } from "../components/ui/Logo";
import { useAuth } from "../contexts/AuthContext";
import { signIn, signUp } from "../services/auth";
import { isSupabaseConfigured } from "../utils/config";

export function AuthForm({ mode }: { mode: "login" | "register" }) {
  const isLogin = mode === "login";
  const { user } = useAuth();
  const nav = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  if (user) return <Navigate to="/app" replace />;

  async function submit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    if (!isSupabaseConfigured) return setError("Supabase isn't configured. Set VITE_SUPABASE_URL and VITE_SUPABASE_ANON_KEY.");
    if (!/^\S+@\S+\.\S+$/.test(email)) return setError("Enter a valid email address.");
    if (password.length < 8) return setError("Use a password with at least 8 characters.");
    setBusy(true);
    const { data, error: err } = await (isLogin ? signIn(email, password) : signUp(email, password));
    setBusy(false);
    if (err) return setError(err.message);
    if (!isLogin && !("session" in data && data.session)) return setNotice("Check your email to confirm your account, then sign in.");
    nav("/app", { replace: true });
  }

  return (
    <div className="grid min-h-screen place-items-center bg-paper-tint px-4">
      <div className="card w-full max-w-sm p-8">
        <Link to="/"><Logo /></Link>
        <h1 className="mt-6 text-2xl font-medium">{isLogin ? "Sign in" : "Create your account"}</h1>
        <form onSubmit={submit} className="mt-6 space-y-4" noValidate>
          <label className="block text-sm font-medium">Email
            <input className="input mt-1" type="email" autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)} />
          </label>
          <label className="block text-sm font-medium">Password
            <input className="input mt-1" type="password" autoComplete={isLogin ? "current-password" : "new-password"} value={password} onChange={(e) => setPassword(e.target.value)} />
          </label>
          {error && <p role="alert" className="text-sm text-red-700">{error}</p>}
          {notice && <p role="status" className="text-sm text-brand-700">{notice}</p>}
          <button className="btn-primary w-full" disabled={busy}>{busy ? "Please wait…" : isLogin ? "Sign in" : "Create account"}</button>
        </form>
        <p className="mt-5 text-sm text-ink-soft">
          {isLogin ? "New here? " : "Already registered? "}
          <Link className="font-medium text-brand-700 underline" to={isLogin ? "/register" : "/login"}>{isLogin ? "Create an account" : "Sign in"}</Link>
        </p>
      </div>
    </div>
  );
}
