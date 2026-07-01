import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../lib/api";
import type { ArticleDetail, Flashcard } from "../types";

export default function Reader() {
  const { id } = useParams<{ id: string }>();
  const articleId = Number(id);
  const [article, setArticle] = useState<ArticleDetail | null>(null);
  const [cards, setCards] = useState<Flashcard[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [newFront, setNewFront] = useState("");
  const [newBack, setNewBack] = useState("");

  const load = () => {
    api.getArticle(articleId).then(setArticle).catch((e) => setError(e.message));
    api.listCards({ article_id: articleId }).then(setCards).catch(() => {});
  };

  useEffect(load, [articleId]);

  async function generate() {
    setBusy(true);
    setError("");
    try {
      const created = await api.generateCards(articleId, 8);
      setCards((prev) => [...created, ...prev]);
      if (created.length === 0) {
        setError(
          "No cards generated. Configure an AI provider in Settings, or add cards manually below."
        );
      }
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }

  async function addManual() {
    if (!newFront.trim() || !newBack.trim()) return;
    const card = await api.createCard(newFront.trim(), newBack.trim(), undefined, articleId);
    setCards((prev) => [card, ...prev]);
    setNewFront("");
    setNewBack("");
  }

  async function deleteCard(cid: number) {
    await api.deleteCard(cid);
    setCards((prev) => prev.filter((c) => c.id !== cid));
  }

  if (error && !article) {
    return <p className="text-rose-400">{error}</p>;
  }
  if (!article) {
    return <p className="text-ink-400">Loading…</p>;
  }

  return (
    <div className="space-y-8">
      <Link to="/library" className="text-xs text-ink-400 hover:text-ink-200">
        ← Library
      </Link>

      <header className="space-y-2">
        {article.favicon && <img src={article.favicon} alt="" className="h-6 w-6 rounded" />}
        <h1 className="text-3xl font-semibold leading-tight tracking-tight">
          {article.title || article.url}
        </h1>
        <p className="text-sm text-ink-400">
          {article.byline && <span>{article.byline} · </span>}
          {article.word_count.toLocaleString()} words
          <span className="mx-2">·</span>
          <a href={article.url} target="_blank" rel="noreferrer" className="text-accent-soft hover:underline">
            source ↗
          </a>
        </p>
        {article.status === "error" && (
          <p className="rounded-lg border border-rose-500/30 bg-rose-500/10 p-3 text-sm text-rose-300">
            {article.error}
          </p>
        )}
      </header>

      <div className="grid gap-8 lg:grid-cols-[1fr_320px]">
        <article className="card max-w-none p-6">
          <div className="whitespace-pre-wrap font-serif text-[17px] leading-relaxed text-ink-200">
            {article.content_text || "No readable content could be extracted from this page."}
          </div>
        </article>

        <aside className="space-y-4">
          <div className="card p-4">
            <div className="flex items-center justify-between">
              <h2 className="text-sm font-semibold">Flashcards</h2>
              <span className="pill bg-ink-800 text-ink-300">{cards.length}</span>
            </div>
            <button className="btn-primary mt-3 w-full" onClick={generate} disabled={busy}>
              {busy ? "Generating…" : "Generate from article"}
            </button>
            {error && <p className="mt-2 text-xs text-amber-300">{error}</p>}
          </div>

          <div className="card p-4">
            <h3 className="label">Add manually</h3>
            <textarea
              className="input mb-2"
              rows={2}
              placeholder="Question (front)"
              value={newFront}
              onChange={(e) => setNewFront(e.target.value)}
            />
            <textarea
              className="input mb-2"
              rows={3}
              placeholder="Answer (back)"
              value={newBack}
              onChange={(e) => setNewBack(e.target.value)}
            />
            <button className="btn-outline w-full" onClick={addManual} disabled={!newFront.trim() || !newBack.trim()}>
              Add card
            </button>
          </div>

          <div className="space-y-2">
            {cards.map((c) => (
              <div key={c.id} className="card group p-3">
                <p className="text-sm font-medium">{c.front}</p>
                <p className="mt-1 text-xs text-ink-400">{c.back}</p>
                <div className="mt-2 flex items-center justify-between">
                  <span className="pill bg-ink-800 text-ink-400">
                    {c.source === "ai" ? "AI" : "manual"}
                  </span>
                  <button
                    className="text-xs text-ink-500 opacity-0 transition-opacity hover:text-rose-400 group-hover:opacity-100"
                    onClick={() => deleteCard(c.id)}
                  >
                    delete
                  </button>
                </div>
              </div>
            ))}
          </div>
        </aside>
      </div>
    </div>
  );
}