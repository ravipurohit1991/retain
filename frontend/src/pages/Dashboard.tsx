import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../lib/api";
import type { Article, Stats } from "../types";
import SaveBar from "../components/SaveBar";
import Sparkline from "../components/Sparkline";

export default function Dashboard() {
  const [stats, setStats] = useState<Stats | null>(null);
  const [recent, setRecent] = useState<Article[]>([]);

  useEffect(() => {
    api.stats().then(setStats).catch(() => {});
    api.listArticles().then(setRecent).catch(() => {});
  }, []);

  return (
    <div className="space-y-8">
      <header>
        <h1 className="text-2xl font-semibold tracking-tight">Dashboard</h1>
        <p className="mt-1 text-ink-400">
          Save what's worth reading. Review what's worth remembering.
        </p>
      </header>

      <section className="card p-5">
        <h2 className="label">Save an article</h2>
        <SaveBar />
      </section>

      <section className="grid grid-cols-2 gap-4 sm:grid-cols-4">
        <Stat label="Due now" value={stats?.due_cards ?? "—"} highlight />
        <Stat label="Total cards" value={stats?.total_cards ?? "—"} />
        <Stat label="Reviews today" value={stats?.reviews_today ?? "—"} />
        <Stat label="Day streak" value={stats?.streak_days ?? "—"} />
      </section>

      {stats && (
        <section className="card p-5">
          <div className="flex items-baseline justify-between">
            <h2 className="text-sm font-semibold text-ink-200">Reviews · last 14 days</h2>
            <span className="text-xs text-ink-400">
              retention {Math.round((stats.retention_rate || 0) * 100)}%
            </span>
          </div>
          <div className="mt-3">
            <Sparkline data={stats.cards_by_day} />
          </div>
          <div className="mt-2 flex justify-between text-[10px] text-ink-500">
            <span>{stats.cards_by_day[0]?.date.slice(5)}</span>
            <span>today</span>
          </div>
        </section>
      )}

      <section>
        <div className="mb-3 flex items-center justify-between">
          <h2 className="text-sm font-semibold text-ink-200">Recent saves</h2>
          <Link to="/library" className="text-xs text-accent-soft hover:underline">
            View all →
          </Link>
        </div>
        {recent.length === 0 ? (
          <EmptyState />
        ) : (
          <div className="space-y-2">
            {recent.slice(0, 5).map((a) => (
              <Link
                key={a.id}
                to={`/articles/${a.id}`}
                className="card flex items-center gap-3 p-3 transition-colors hover:border-ink-700"
              >
                {a.favicon ? (
                  <img src={a.favicon} alt="" className="h-5 w-5 rounded" />
                ) : (
                  <div className="h-5 w-5 rounded bg-ink-700" />
                )}
                <div className="min-w-0 flex-1">
                  <p className="truncate text-sm font-medium">{a.title || a.url}</p>
                  <p className="truncate text-xs text-ink-500">{a.byline || a.url}</p>
                </div>
                <span className="pill bg-ink-800 text-ink-300">{a.card_count} cards</span>
              </Link>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}

function Stat({
  label,
  value,
  highlight,
}: {
  label: string;
  value: number | string;
  highlight?: boolean;
}) {
  return (
    <div
      className={`card p-4 ${
        highlight && typeof value === "number" && value > 0
          ? "border-accent/40"
          : ""
      }`}
    >
      <div
        className={`text-2xl font-semibold ${
          highlight ? "text-accent-soft" : "text-ink-100"
        }`}
      >
        {value}
      </div>
      <div className="mt-0.5 text-xs text-ink-400">{label}</div>
    </div>
  );
}

function EmptyState() {
  return (
    <div className="card p-8 text-center text-ink-400">
      <p className="text-sm">No articles yet. Paste a URL above to save your first one.</p>
    </div>
  );
}