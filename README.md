<div align="center">

# 🧠 Retain

**Read it later. Remember it forever.**

A self-hosted read-it-later app that turns the articles you save into
spaced-repetition flashcards — so the knowledge actually sticks instead of
rotting in a bookmark folder.

[Features](#-features) · [Quick start](#-quick-start) · [Screenshots](#-screenshots) · [How it works](#-how-it-works) · [Self-hosting](#-self-hosting-with-docker) · [API](#-api)

</div>

---

## 📸 Screenshots

<div align="center">

**Dashboard** — save an article, see what's due, track streaks and retention.

<img src="screenshots/dashboard.png" alt="Retain dashboard" width="900" />

**Library** — all your saved articles, cleanly listed.

<img src="screenshots/library.png" alt="Retain library" width="900" />

**Reader** — distraction-free reading + manual or AI-generated flashcards.

<img src="screenshots/reader.png" alt="Retain reader" width="900" />

**Review** — SM-2 scheduled cards. Rate recall from *Blackout* to *Perfect*.

<img src="screenshots/review-question.png" alt="Retain review question" width="900" />

<img src="screenshots/review-answer.png" alt="Retain review answer revealed" width="900" />

**Decks** — organize knowledge by topic.

<img src="screenshots/decks.png" alt="Retain decks" width="900" />

**Settings** — plug in your own OpenAI-compatible key or local Ollama server.

<img src="screenshots/settings.png" alt="Retain settings" width="900" />

</div>

---

## The problem

You save an article. You tell yourself you'll read it. You never do — or you do,
and a week later you've forgotten 90% of it. Existing read-it-later apps (Pocket,
Instapaper, even the now-shut-down Omnivore) solve *saving*. None of them solve
*remembering*.

## The idea

**Retain fuses three things that have never been fused into one self-hosted app:**

1. **Read-it-later** — paste a URL, get a clean, ad-free reader view.
2. **AI extraction** — the article is distilled into a handful of Q&A flashcards
   capturing the durable concepts (not trivia).
3. **Spaced repetition** — cards are scheduled with the SM-2 algorithm, the same
   engine behind Anki, so each concept comes back right before you'd forget it.

The result: every article you save becomes a permanent, reviewable piece of
knowledge. Your reading queue stops being a graveyard and starts being a library
that compounds.

## 🤖 What is the AI for?

The AI is **optional**. Its only job is to save you time:

- **AI on** — when you save an article, Retain automatically generates a handful
  of Q&A flashcards from the text, ready for review.
- **AI off** — you read the article in the built-in reader and create flashcards
  by hand. Everything else (review scheduling, stats, decks) works exactly the
  same.

You can run Retain completely offline with a local Ollama model, or with any
OpenAI-compatible provider. No vendor lock-in, no required subscription.

## ✨ Features

- 📥 **One-click save** — paste a URL or use the browser extension; Retain fetches
  and extracts the readable content.
- 🤖 **AI flashcards** — works with any OpenAI-compatible API (OpenAI, OpenRouter,
  Together, Groq) **or a local Ollama server**. No key? No problem — create cards
  manually. Nothing is locked behind a paywall.
- 🔁 **SM-2 spaced repetition** — a real review queue with ease factors,
  intervals, and scheduling. Rate your recall from *blackout* to *perfect*.
- 📊 **Dashboard** — due-count, day streak, 14-day review sparkline, retention rate.
- 🗂️ **Decks** — organize cards by topic; review a single deck or all of them.
- 🔐 **Self-hosted & private** — your reading history and reviews live on your own
  machine in a SQLite file. No accounts, no telemetry, no cloud.
- 🎨 **Polished dark UI** — React + TypeScript + Tailwind, responsive, keyboard-friendly.
- 🐳 **One-command Docker deploy.**

## 🚀 Quick start

### Prerequisites
- Python 3.11+ and Node 20+ for local dev
- _or_ just Docker for the hosted route

### Option A — Local dev (recommended for trying it out)

```bash
git clone https://github.com/ravipurohit1991/retain.git
cd retain

# macOS / Linux
./dev.sh

# Windows (PowerShell)
.\dev.ps1
```

Then open **http://localhost:5173**.

The script creates a Python venv, installs deps, copies `.env.example` to
`.env` (AI disabled by default), and starts both the API (`:8000`) and the UI
(`:5173`).

> Port 8000 already taken on your machine? Start the backend on another port and
> update the `target` in `frontend/vite.config.ts` (dev) or `frontend/nginx.conf`
> (Docker).

### Option B — Docker

```bash
git clone https://github.com/ravipurohit1991/retain.git
cd retain
docker compose up --build
```

Open **http://localhost:8080**. Your database persists in `./data/retain.db`.

### Enable AI (optional)

1. Open **Settings** in the app (or edit `backend/.env`).
2. Pick a provider:
   - **OpenAI / compatible** → set `AI_PROVIDER=openai`, `AI_API_KEY=sk-…`,
     `AI_MODEL=gpt-4o-mini` (or any model your provider supports).
   - **Ollama (local, free)** → `AI_PROVIDER=ollama`, `OLLAMA_MODEL=llama3.1`,
     and run `ollama pull llama3.1` locally.
3. Save. New articles will auto-generate flashcards.

Retain is fully usable without AI — you just create cards by hand in the reader.

## 🧩 How it works

```
 Browser                Retain backend (FastAPI)            Retain UI (React)
┌─────────┐  POST /articles   ┌──────────────────────┐      ┌──────────────┐
│ ext /   │ ───────────────▶  │ fetch + trafilatura   │      │  Dashboard   │
│ paste   │                   │ extract clean text    │      │  Library     │
└─────────┘                   │         │             │      │  Reader      │
                              │         ▼             │◀────▶│  Review (SM-2)│
                              │ AI provider (optional)│      │  Decks       │
                              │ → Q&A flashcards      │      │  Settings    │
                              │         │             │      └──────────────┘
                              │         ▼             │
                              │  SQLite (articles,    │
                              │  flashcards, reviews) │
                              └──────────────────────┘
```

1. You save a URL. The backend downloads it and uses
   [`trafilatura`](https://github.com/adbar/trafilatura) to extract the main
   content, title, and author.
2. If AI is configured, the extracted text is sent to your chosen provider with a
   prompt that asks for durable-concept Q&A pairs. The response is parsed into
   flashcards. (No AI? Skip — add cards manually.)
3. Each card enters the SM-2 review queue. When you review, you rate your recall
   (0–5); the algorithm updates the card's ease factor and reschedules it.
4. The dashboard surfaces what's due, your streak, and your retention rate.

## 🛠️ Tech stack

| Layer    | Tech |
|----------|------|
| Backend  | Python, FastAPI, SQLAlchemy, SQLite, trafilatura |
| AI       | OpenAI-compatible HTTP API · Ollama (local) |
| Frontend | React, TypeScript, Vite, Tailwind CSS, React Router |
| Deploy   | Docker, docker-compose, Nginx |
| Extension| Manifest V3 (Chrome / Edge / Firefox) |

## 📡 API

Interactive docs at `http://localhost:8000/docs` (Swagger). Highlights:

| Method | Path | Purpose |
|--------|------|---------|
| `POST` | `/articles` | Save + extract a URL (optionally generate cards) |
| `GET`  | `/articles` / `/articles/{id}` | List / get an article |
| `POST` | `/articles/{id}/generate` | (Re)generate flashcards from an article |
| `GET` / `POST` | `/flashcards` | List / create cards |
| `GET`  | `/review/due` | Cards due now |
| `POST` | `/review/{id}` | Submit a review quality (0–5) → SM-2 reschedule |
| `GET`  | `/decks` / `POST` `/decks` | Manage decks |
| `GET`  | `/stats` | Dashboard metrics |
| `GET` / `PUT` | `/settings/ai` | Read / update AI provider config |

## 🌐 Browser extension

Save any page in one click from the toolbar. See
[`extension/README.md`](extension/README.md).

## 🗺️ Roadmap

- [ ] Highlight-to-card: select text in the reader → instant flashcard
- [ ] RSS / newsletter-to-inbox: pipe feeds straight into your queue
- [ ] Bulk import from Pocket / Omnivore exports
- [ ] Per-deck review goals & heat-map calendar
- [ ] Image occlusion cards
- [ ] Mobile-friendly PWA + offline review
- [ ] Multi-user mode for teams/shared decks

Contributions welcome — see [Contributing](#-contributing).

## 🤝 Contributing

Retain is early and actively shaped. Good first issues:

- More AI providers / a streaming generation UI
- Export/import (Anki `.apkg`, CSV)
- Reader annotations & highlights
- Accessibility audit

```bash
git checkout -b feat/my-feature
# ... make changes ...
pytest  # (tests TBD — see Roadmap)
```

Please open an issue first for larger changes so we can align on direction.

## 📄 License

MIT © Ravi Purushottam. See [LICENSE](LICENSE).

---

<div align="center">

Built for people whose "read later" list has become a guilt pile.

If Retain is useful, a ⭐ is the cheapest way to help others find it.

**Author:** Ravi Purushottam · ravi.purushottamrajpurohit@gmail.com

</div>