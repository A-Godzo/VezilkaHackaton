import { useState } from "react";
import { NavLink, Outlet } from "react-router-dom";
import { Library, LayoutDashboard, Menu, Settings, Upload, X } from "lucide-react";
import { Logo } from "../components/ui/Logo";

const nav = [
  { to: "/app", label: "Dashboard", icon: LayoutDashboard, end: true },
  { to: "/app/upload", label: "Upload", icon: Upload },
  { to: "/app/library", label: "My library", icon: Library },
  { to: "/app/settings", label: "Settings", icon: Settings },
];

function NavList({ onClick }: { onClick?: () => void }) {
  return (
    <nav className="flex flex-col gap-1" aria-label="Main">
      {nav.map(({ to, label, icon: Icon, end }) => (
        <NavLink key={to} to={to} end={end} onClick={onClick}
          className={({ isActive }) =>
            `flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium ${
              isActive ? "bg-brand-50 text-brand-800" : "text-ink-soft hover:bg-paper-tint"}`}>
          <Icon size={18} /> {label}
        </NavLink>
      ))}
    </nav>
  );
}

export function AppLayout() {
  const [open, setOpen] = useState(false);
  return (
    <div className="min-h-screen lg:flex">
      <aside className="hidden w-60 shrink-0 border-r border-paper-line bg-white p-5 lg:block">
        <div className="mb-8"><Logo /></div>
        <NavList />
      </aside>

      <header className="flex items-center justify-between border-b border-paper-line bg-white px-4 py-3 lg:hidden">
        <Logo />
        <button className="btn-secondary !p-2" onClick={() => setOpen(true)} aria-label="Open menu"><Menu size={20} /></button>
      </header>
      {open && (
        <div className="fixed inset-0 z-40 bg-ink/40 lg:hidden" onClick={() => setOpen(false)}>
          <div className="h-full w-64 bg-white p-5" onClick={(e) => e.stopPropagation()}>
            <div className="mb-6 flex items-center justify-between">
              <Logo />
              <button onClick={() => setOpen(false)} aria-label="Close menu"><X size={20} /></button>
            </div>
            <NavList onClick={() => setOpen(false)} />
          </div>
        </div>
      )}

      <main className="min-w-0 flex-1 px-4 py-8 sm:px-8 lg:px-12">
        <div className="mx-auto max-w-5xl"><Outlet /></div>
      </main>
    </div>
  );
}
