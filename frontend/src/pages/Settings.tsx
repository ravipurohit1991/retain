import { useEffect, useState } from "react";
import { api } from "../lib/api";
import type { AISettings } from "../types";

export default function Settings() {
  const [s, setS] = useState<AISettings | null>(null);
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    api.getAISettings().then(setS).catch((e) => setError(e.message));
  }, []);

  if (!s) return <p className="text-ink-400">{error || "Loading…"}</p>;

  function set<K extends keyof AISettings>(key: K, value: AISettings[K]) {
    setS((prev) => (prev ? { ...prev, [key]: value } : prev));
    setSaved(false);
  }

  async function save() {
    if (!s) return;
    setSaving(true);
    setError("");
    try {
      const out = await api.updateAISettings(s);
      setS(out);
      setSaved(true);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setSaving(false);
    }
  }

  async function clearKey() {
    const out = await api.clearAPIKey();
    setS(out);
    setSaved(true);
  }

  const needsKey = s.ai_provider === "openai" || s.ai_provider === "custom";
  const showBaseUrl = s.ai_provider === "custom" || s.ai_provider === "openai";

  return (
    <div className="max-w-2xl space-y-6">
      <h1 className="text-2xl font-semibold tracking-tight">Settings</h1>

      <section className="card p-5 space-y-4">
        <div>
          <h2 className="text-sm font-semibold text-ink-200">AI card generation</h2>
          <p className="mt-1 text-xs text-ink-400">
            Optional. Without AI you can still save articles and create flashcards manually.
            Works with any OpenAI-compatible API (OpenAI, OpenRouter, Together, Groq) or a
            local Ollama server.
          </p>
        </div>

        <div>
          <label className="label">Provider</label>
          <select
            className="input"
            value={s.ai_provider}
            onChange={(e) => set("ai_provider", e.target.value as AISettings["ai_provider"])}
          >
            <option value="none">None — manual cards only</option>
            <option value="openai">OpenAI (or compatible)</option>
            <option value="ollama">Ollama (local)</option>
            <option value="custom">Custom OpenAI-compatible endpoint</option>
          </select>
        </div>

        {s.ai_provider !== "none" && s.ai_provider !== "ollama" && (
          <>
            <div>
              <label className="label">Model</label>
              <input
                className="input"
                placeholder="gpt-4o-mini"
                value={s.ai_model}
                onChange={(e) => set("ai_model", e.target.value)}
              />
            </div>
            {showBaseUrl && (
              <div>
                <label className="label">Base URL</label>
                <input
                  className="input"
                  placeholder="https://api.openai.com/v1"
                  value={s.ai_base_url}
                  onChange={(e) => set("ai_base_url", e.target.value)}
                />
              </div>
            )}
            <div>
              <label className="label">
                API key {s.api_key_set && <span className="text-emerald-400">(set)</span>}
              </label>
              <input
                className="input"
                type="password"
                placeholder={s.api_key_set ? "•••••••• (leave blank to keep)" : "sk-…"}
                value={s.ai_api_key}
                onChange={(e) => set("ai_api_key", e.target.value)}
              />
              {s.api_key_set && (
                <button className="mt-2 text-xs text-rose-400 hover:underline" onClick={clearKey}>
                  Clear stored key
                </button>
              )}
            </div>
          </>
        )}

        {s.ai_provider === "ollama" && (
          <>
            <div>
              <label className="label">Ollama base URL</label>
              <input
                className="input"
                placeholder="http://localhost:11434"
                value={s.ollama_base_url}
                onChange={(e) => set("ollama_base_url", e.target.value)}
              />
            </div>
            <div>
              <label className="label">Model</label>
              <input
                className="input"
                placeholder="llama3.1"
                value={s.ollama_model}
                onChange={(e) => set("ollama_model", e.target.value)}
              />
            </div>
          </>
        )}

        <div className="flex items-center gap-3">
          <button className="btn-primary" onClick={save} disabled={saving || s.ai_provider === "none"}>
            {saving ? "Saving…" : "Save settings"}
          </button>
          {saved && <span className="text-xs text-emerald-400">Saved</span>}
          {error && <span className="text-xs text-rose-400">{error}</span>}
        </div>

        <p className="rounded-lg border border-ink-800 bg-ink-950/60 p-3 text-xs text-ink-400">
          Settings are stored in the local Retain database. They override the matching
          environment variables from <code className="text-ink-300">.env</code>.
        </p>
      </section>
    </div>
  );
}