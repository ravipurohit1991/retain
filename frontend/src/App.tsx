import { NavLink, Route, Routes, useLocation, useNavigate } from "react-router-dom";
import { useCallback, useEffect, useState } from "react";
import { api } from "./lib/api";
import Dashboard from "./pages/Dashboard";
import Library from "./pages/Library";
import Reader from "./pages/Reader";
import Review from "./pages/Review";
import Decks from "./pages/Decks";
import Settings from "./pages/Settings";

export default function App() {
  const navigate = useNavigate();
  const location = useLocation();
  const [due, setDue] = useState(0);
  const [aiEnabled, setAiEnabled] = useState(false);

  const refreshAi = useCallback(() => {
    api.root().then((r) => setAiEnabled(r.ai_enabled)).catch(() => {});
  }, []);

  useEffect(() => {
    refreshAi();
    const refreshStats = () => api.stats().then((s) => setDue(s.due_cards)).catch(() => {});
    refreshStats();

    const statsInterval = setInterval(refreshStats, 30000);
    const aiInterval = setInterval(refreshAi, 10000);
    const onFocus = () => refreshAi();
    window.addEventListener("focus", onFocus);

    return () => {
      clearInterval(statsInterval);
      clearInterval(aiInterval);
      window.removeEventListener("focus", onFocus);
    };
  }, [refreshAi]);

  // Re-check AI status when the user returns from the Settings page.
  useEffect(() => {
    if (location.pathname === "/settings") {
      const id = setInterval(() => {
        if (document.visibilityState === "visible") {
          refreshAi();
        }
      }, 2000);
      return () => clearInterval(id);
    }
  }, [location.pathname, refreshAi]);

  return (
    <div className="flex h-full min-h-screen">
      <aside className="hidden w-60 shrink-0 flex-col border-r border-ink-800 bg-ink-900/50 px-4 py-5 md:flex">
        <button
          onClick={() => navigate("/")}
          className="mb-8 flex items-center gap-2.5 text-left"
        >
          <Logo />
          <span className="text-lg font-semibold tracking-tight">Retain</span>
        </button>

        <nav className="flex flex-1 flex-col gap-1">
          <NavItem to="/" label="Dashboard" icon="▦" />
          <NavItem to="/library" label="Library" icon="▦" />
          <NavItem to="/decks" label="Decks" icon="▦" />
          <NavItem to="/review" label="Review" icon="▦" badge={due > 0 ? due : undefined} />
          <NavItem to="/settings" label="Settings" icon="▦" />
        </nav>

        <div className="mt-4 rounded-lg border border-ink-800 bg-ink-950/60 p-3 text-xs text-ink-400">
          <div className="flex items-center gap-2">
            <span
              className={`h-2 w-2 rounded-full ${
                aiEnabled ? "bg-emerald-400" : "bg-ink-500"
              }`}
            />
            {aiEnabled ? "AI extraction on" : "AI off · manual mode"}
          </div>
          <p className="mt-2 leading-relaxed">
            Self-hosted. Your reading & reviews stay on your machine.
          </p>
        </div>
      </aside>

      <main className="flex-1 overflow-y-auto">
        <div className="mx-auto max-w-5xl px-5 py-8 md:px-10">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/library" element={<Library />} />
            <Route path="/articles/:id" element={<Reader />} />
            <Route path="/review" element={<Review />} />
            <Route path="/decks" element={<Decks />} />
            <Route path="/settings" element={<Settings />} />
          </Routes>
        </div>
      </main>
    </div>
  );
}

function NavItem({
  to,
  label,
  badge,
}: {
  to: string;
  label: string;
  icon: string;
  badge?: number;
}) {
  return (
    <NavLink
      to={to}
      end={to === "/" || to === "/library"}
      className={({ isActive }) =>
        `flex items-center justify-between rounded-lg px-3 py-2 text-sm font-medium transition-colors ${
          isActive
            ? "bg-ink-800 text-ink-50"
            : "text-ink-400 hover:bg-ink-800/50 hover:text-ink-100"
        }`
      }
    >
      <span>{label}</span>
      {badge != null && (
        <span className="pill bg-accent/20 text-accent-soft">{badge}</span>
      )}
    </NavLink>
  );
}

function Logo() {
  return (
    <svg width="28" height="28" viewBox="0 0 64 64" fill="none">
      <rect width="64" height="64" rx="14" fill="#0f1117" />
      <path
        d="M18 20h28M18 32h28M18 44h18"
        stroke="#a5b4fc"
        strokeWidth="4.5"
        strokeLinecap="round"
      />
      <circle cx="48" cy="44" r="7" fill="#6366f1" />
    </svg>
  );
}