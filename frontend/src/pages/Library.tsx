import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../lib/api";
import type { Article } from "../types";
import SaveBar from "../components/SaveBar";

export default function Library() {
  const [items, setItems] = useState<Article[]>([]);
  const [loading, setLoading] = useState(true);

  const load = () => {
    setLoading(true);
    api.listArticles().then(setItems).finally(() => setLoading(false));
  };

  useEffect(load, []);

  async function archive(id: number) {
    await api.updateArticle(id, { archived: true });
    load();
  }
  async function remove(id: number) {
    await api.deleteArticle(id);
    load();
  }

  return (
    <div className="space-y-6">
      <header className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold tracking-tight">Library</h1>
      </header>

      <section className="card p-4">
        <SaveBar compact />
      </section>

      {loading ? (
        <p className="text-sm text-ink-400">Loading…</p>
      ) : items.length === 0 ? (
        <div className="card p-10 text-center text-ink-400">
          Your library is empty. Save an article to get started.
        </div>
      ) : (
        <ul className="space-y-2">
          {items.map((a) => (
            <li key={a.id} className="card group flex items-center gap-3 p-3">
              {a.favicon ? (
                <img src={a.favicon} alt="" className="h-5 w-5 rounded" />
              ) : (
                <div className="h-5 w-5 rounded bg-ink-700" />
              )}
              <Link to={`/articles/${a.id}`} className="min-w-0 flex-1">
                <p className="truncate text-sm font-medium hover:text-accent-soft">
                  {a.title || a.url}
                </p>
                <p className="truncate text-xs text-ink-500">
                  {a.byline || a.url} · {a.word_count.toLocaleString()} words
                </p>
              </Link>
              {a.status === "error" && (
                <span className="pill bg-rose-500/15 text-rose-300">error</span>
              )}
              {!a.cards_generated && a.status === "fetched" && (
                <span className="pill bg-amber-500/15 text-amber-300">no cards</span>
              )}
              <span className="pill bg-ink-800 text-ink-300">{a.card_count} cards</span>
              <div className="flex items-center gap-1 opacity-0 transition-opacity group-hover:opacity-100">
                <button className="btn-ghost px-2" onClick={() => archive(a.id)} title="Archive">
                  Archive
                </button>
                <button className="btn-ghost px-2 text-rose-400" onClick={() => remove(a.id)} title="Delete">
                  Delete
                </button>
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}