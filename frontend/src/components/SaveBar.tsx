import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../lib/api";

export default function SaveBar({ compact = false }: { compact?: boolean }) {
  const navigate = useNavigate();
  const [url, setUrl] = useState("");
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");

  async function save() {
    const u = url.trim();
    if (!u) return;
    setBusy(true);
    setErr("");
    try {
      const article = await api.createArticle(u);
      setUrl("");
      navigate(`/articles/${article.id}`);
    } catch (e) {
      setErr((e as Error).message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div>
      <div className="flex flex-col gap-2 sm:flex-row">
        <input
          className="input flex-1"
          placeholder="Paste an article URL…"
          value={url}
          onChange={(e) => setUrl(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && save()}
          disabled={busy}
        />
        <button className="btn-primary" onClick={save} disabled={busy || !url.trim()}>
          {busy ? "Saving…" : "Save & extract"}
        </button>
      </div>
      {!compact && err && <p className="mt-2 text-sm text-rose-400">{err}</p>}
    </div>
  );
}