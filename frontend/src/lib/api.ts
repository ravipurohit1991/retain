const BASE = "/api";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...(init?.headers || {}) },
    ...init,
  });
  if (res.status === 204) return undefined as T;
  if (!res.ok) {
    let detail = `${res.status} ${res.statusText}`;
    try {
      const body = await res.json();
      detail = body.detail || detail;
    } catch {
      /* ignore */
    }
    throw new Error(detail);
  }
  return res.json() as Promise<T>;
}

export const api = {
  // meta
  root: () => request<{ name: string; version: string; ai_enabled: boolean }>("/"),

  // stats
  stats: () => request<import("../types").Stats>("/stats"),

  // articles
  listArticles: (archived = false) =>
    request<import("../types").Article[]>(`/articles?archived=${archived}`),
  getArticle: (id: number) =>
    request<import("../types").ArticleDetail>(`/articles/${id}`),
  createArticle: (url: string, deck_id?: number, generate_cards = true) =>
    request<import("../types").Article>("/articles", {
      method: "POST",
      body: JSON.stringify({ url, deck_id, generate_cards }),
    }),
  updateArticle: (id: number, data: Partial<{ deck_id: number | null; archived: boolean; title: string }>) =>
    request<import("../types").Article>(`/articles/${id}`, {
      method: "PATCH",
      body: JSON.stringify(data),
    }),
  deleteArticle: (id: number) =>
    request<void>(`/articles/${id}`, { method: "DELETE" }),
  generateCards: (id: number, max_cards = 8) =>
    request<import("../types").Flashcard[]>(`/articles/${id}/generate`, {
      method: "POST",
      body: JSON.stringify({ max_cards }),
    }),

  // flashcards
  listCards: (params?: { deck_id?: number; article_id?: number }) => {
    const q = new URLSearchParams();
    if (params?.deck_id != null) q.set("deck_id", String(params.deck_id));
    if (params?.article_id != null) q.set("article_id", String(params.article_id));
    return request<import("../types").Flashcard[]>(`/flashcards?${q}`);
  },
  createCard: (front: string, back: string, deck_id?: number, article_id?: number) =>
    request<import("../types").Flashcard>("/flashcards", {
      method: "POST",
      body: JSON.stringify({ front, back, deck_id, article_id }),
    }),
  updateCard: (id: number, data: Partial<{ front: string; back: string; deck_id: number | null; suspended: boolean }>) =>
    request<import("../types").Flashcard>(`/flashcards/${id}`, {
      method: "PATCH",
      body: JSON.stringify(data),
    }),
  deleteCard: (id: number) => request<void>(`/flashcards/${id}`, { method: "DELETE" }),

  // decks
  listDecks: () => request<import("../types").Deck[]>("/decks"),
  createDeck: (name: string, description = "") =>
    request<import("../types").Deck>("/decks", {
      method: "POST",
      body: JSON.stringify({ name, description }),
    }),
  deleteDeck: (id: number) => request<void>(`/decks/${id}`, { method: "DELETE" }),

  // review
  dueCards: (deck_id?: number) =>
    request<import("../types").Flashcard[]>(
      `/review/due${deck_id != null ? `?deck_id=${deck_id}` : ""}`
    ),
  submitReview: (id: number, quality: number) =>
    request<import("../types").ReviewResult>(`/review/${id}`, {
      method: "POST",
      body: JSON.stringify({ quality }),
    }),

  // settings
  getAISettings: () => request<import("../types").AISettings>("/settings/ai"),
  updateAISettings: (data: Partial<import("../types").AISettings>) =>
    request<import("../types").AISettings>("/settings/ai", {
      method: "PUT",
      body: JSON.stringify(data),
    }),
  clearAPIKey: () =>
    request<import("../types").AISettings>("/settings/ai/key", { method: "DELETE" }),
};