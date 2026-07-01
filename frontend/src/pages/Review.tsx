import { useCallback, useEffect, useState } from "react";
import { api } from "../lib/api";
import type { Flashcard, ReviewResult } from "../types";

const RATINGS = [
  { q: 0, label: "Blackout", color: "bg-rose-600", hint: "no idea" },
  { q: 2, label: "Hard", color: "bg-amber-600", hint: "struggled" },
  { q: 3, label: "Good", color: "bg-yellow-600", hint: "with effort" },
  { q: 4, label: "Easy", color: "bg-lime-600", hint: "some hesitation" },
  { q: 5, label: "Perfect", color: "bg-emerald-600", hint: "instant" },
];

export default function Review() {
  const [queue, setQueue] = useState<Flashcard[]>([]);
  const [idx, setIdx] = useState(0);
  const [revealed, setRevealed] = useState(false);
  const [last, setLast] = useState<ReviewResult | null>(null);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);

  const load = useCallback(() => {
    setLoading(true);
    api.dueCards().then((cards) => {
      setQueue(cards);
      setIdx(0);
      setRevealed(false);
      setLast(null);
    }).finally(() => setLoading(false));
  }, []);

  useEffect(load, [load]);

  const card = queue[idx];

  async function rate(quality: number) {
    if (!card || busy) return;
    setBusy(true);
    try {
      const result = await api.submitReview(card.id, quality);
      setLast(result);
      setRevealed(false);
      setIdx((i) => i + 1);
    } finally {
      setBusy(false);
    }
  }

  const done = !loading && idx >= queue.length;

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <header className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold tracking-tight">Review</h1>
        {queue.length > 0 && (
          <span className="text-sm text-ink-400">
            {idx + (done ? 0 : 1)} / {queue.length}
          </span>
        )}
      </header>

      {loading ? (
        <p className="text-ink-400">Loading…</p>
      ) : done ? (
        <div className="card p-10 text-center">
          <div className="text-4xl">🎉</div>
          <h2 className="mt-3 text-lg font-semibold">All caught up</h2>
          <p className="mt-1 text-sm text-ink-400">
            You reviewed {queue.length} {queue.length === 1 ? "card" : "cards"}.
            {last && (
              <> Next review in {last.interval_days} day{last.interval_days === 1 ? "" : "s"}.</>
            )}
          </p>
          <button className="btn-outline mt-5" onClick={load}>Check for more</button>
        </div>
      ) : card ? (
        <>
          <div
            className="card min-h-[280px] cursor-pointer p-8 transition-colors hover:border-ink-700"
            onClick={() => setRevealed(true)}
          >
            <p className="mb-3 text-xs uppercase tracking-wide text-ink-500">Question</p>
            <p className="text-xl font-medium leading-relaxed">{card.front}</p>

            {revealed ? (
              <div className="mt-6 border-t border-ink-800 pt-6">
                <p className="mb-2 text-xs uppercase tracking-wide text-ink-500">Answer</p>
                <p className="text-lg leading-relaxed text-ink-200">{card.back}</p>
              </div>
            ) : (
              <p className="mt-8 text-sm text-ink-500">Click to reveal answer</p>
            )}
          </div>

          {revealed ? (
            <div className="space-y-2">
              <p className="text-center text-xs text-ink-500">How well did you recall it?</p>
              <div className="grid grid-cols-5 gap-2">
                {RATINGS.map((r) => (
                  <button
                    key={r.q}
                    onClick={() => rate(r.q)}
                    disabled={busy}
                    className={`rounded-lg ${r.color} px-2 py-3 text-xs font-semibold text-white transition-opacity hover:opacity-90 disabled:opacity-50`}
                  >
                    {r.label}
                    <span className="mt-0.5 block text-[10px] font-normal opacity-80">{r.hint}</span>
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <button className="btn-primary w-full" onClick={() => setRevealed(true)}>
              Reveal answer
            </button>
          )}

          {last && (
            <p className="text-center text-xs text-ink-500">
              Previous card rescheduled to {new Date(last.next_due).toLocaleDateString()} ·
              ease {last.ease.toFixed(2)}
            </p>
          )}
        </>
      ) : (
        <div className="card p-10 text-center">
          <h2 className="text-lg font-semibold">Nothing due right now</h2>
          <p className="mt-1 text-sm text-ink-400">
            Save articles and generate flashcards to build your review queue.
          </p>
        </div>
      )}
    </div>
  );
}