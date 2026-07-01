import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../lib/api";
import type { Deck } from "../types";

export default function Decks() {
  const [decks, setDecks] = useState<Deck[]>([]);
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");

  const load = () => api.listDecks().then(setDecks).catch(() => {});
  useEffect(() => { load(); }, []);

  async function create() {
    if (!name.trim()) return;
    await api.createDeck(name.trim(), description.trim());
    setName("");
    setDescription("");
    load();
  }

  async function remove(id: number) {
    await api.deleteDeck(id);
    load();
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-semibold tracking-tight">Decks</h1>

      <section className="card p-5">
        <h2 className="label">New deck</h2>
        <div className="flex flex-col gap-2 sm:flex-row">
          <input
            className="input flex-1"
            placeholder="Deck name (e.g. Machine Learning)"
            value={name}
            onChange={(e) => setName(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && create()}
          />
          <input
            className="input flex-1"
            placeholder="Description (optional)"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
          />
          <button className="btn-primary" onClick={create} disabled={!name.trim()}>
            Create
          </button>
        </div>
      </section>

      {decks.length === 0 ? (
        <div className="card p-10 text-center text-ink-400">
          No decks yet. Cards without a deck live in your general review queue.
        </div>
      ) : (
        <div className="grid gap-3 sm:grid-cols-2">
          {decks.map((d) => (
            <div key={d.id} className="card group p-4">
              <div className="flex items-start justify-between">
                <div>
                  <h3 className="font-semibold">{d.name}</h3>
                  {d.description && (
                    <p className="mt-0.5 text-xs text-ink-400">{d.description}</p>
                  )}
                </div>
                <button
                  className="text-xs text-ink-500 opacity-0 transition-opacity hover:text-rose-400 group-hover:opacity-100"
                  onClick={() => remove(d.id)}
                >
                  delete
                </button>
              </div>
              <div className="mt-4 flex items-center gap-4 text-sm">
                <span className="text-ink-300">{d.card_count} cards</span>
                {d.due_count > 0 && (
                  <Link to="/review" className="text-accent-soft hover:underline">
                    {d.due_count} due →
                  </Link>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}