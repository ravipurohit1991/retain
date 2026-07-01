export interface Deck {
  id: number;
  name: string;
  description: string;
  created_at: string;
  card_count: number;
  due_count: number;
}

export interface Article {
  id: number;
  url: string;
  title: string;
  author: string;
  byline: string;
  excerpt: string;
  word_count: number;
  favicon: string;
  status: "saved" | "fetched" | "error";
  error: string;
  deck_id: number | null;
  cards_generated: boolean;
  archived: boolean;
  created_at: string;
  updated_at: string;
  card_count: number;
}

export interface ArticleDetail extends Article {
  content_html: string;
  content_text: string;
}

export interface Flashcard {
  id: number;
  article_id: number | null;
  deck_id: number | null;
  front: string;
  back: string;
  source: "ai" | "manual";
  ease: number;
  interval_days: number;
  repetitions: number;
  due: string;
  last_reviewed: string | null;
  suspended: boolean;
  created_at: string;
}

export interface ReviewResult {
  card: Flashcard;
  interval_days: number;
  ease: number;
  next_due: string;
}

export interface Stats {
  total_cards: number;
  due_cards: number;
  total_articles: number;
  reviews_today: number;
  reviews_7d: number;
  streak_days: number;
  retention_rate: number;
  cards_by_day: { date: string; count: number }[];
}

export interface AISettings {
  ai_provider: "none" | "openai" | "ollama" | "custom";
  ai_api_key: string;
  ai_base_url: string;
  ai_model: string;
  ollama_base_url: string;
  ollama_model: string;
  has_ai: boolean;
  api_key_set: boolean;
}