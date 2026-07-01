"""AI flashcard generation.

Supports any OpenAI-compatible Chat Completions endpoint (OpenAI, OpenRouter,
Together, Groq, local Ollama via its OpenAI shim, lmql, vLLM, etc.) and Ollama's
native API. Returns a list of (front, back) Q&A pairs derived from article text.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Optional

import httpx

from app.config import Settings


@dataclass
class GeneratedCard:
    front: str
    back: str


SYSTEM_PROMPT = (
    "You are an expert study-card author. Given an article, produce concise "
    "question/answer flashcards that capture the most important, durable facts "
    "and concepts a reader should remember. "
    "Rules: ask specific questions with a single clear answer; keep answers under "
    "two sentences; avoid trivia and avoid questions whose answers appear only in "
    "one sentence of passing detail; prefer conceptual understanding over dates/numbers. "
    "Return ONLY a JSON array of objects with 'front' and 'back' string fields. "
    "Do not wrap the JSON in markdown code fences."
)


def _truncate(text: str, chars: int = 12000) -> str:
    return text[:chars]


def _parse_cards(raw: str) -> list[GeneratedCard]:
    """Robustly extract a JSON array of {front, back} from model output."""
    # Strip code fences if present.
    raw = raw.strip()
    if raw.startswith("```"):
        raw = re.sub(r"^```[a-zA-Z]*\n?", "", raw)
        raw = re.sub(r"\n?```$", "", raw).strip()

    # Find the first JSON array in the output.
    match = re.search(r"\[.*\]", raw, re.DOTALL)
    candidate = match.group(0) if match else raw

    try:
        data = json.loads(candidate)
    except json.JSONDecodeError:
        return []

    cards: list[GeneratedCard] = []
    if isinstance(data, list):
        for item in data:
            if not isinstance(item, dict):
                continue
            front = str(item.get("front") or item.get("q") or item.get("question") or "").strip()
            back = str(item.get("back") or item.get("a") or item.get("answer") or "").strip()
            if front and back:
                cards.append(GeneratedCard(front=front, back=back))
    return cards


def generate_cards(
    text: str,
    settings: Settings,
    max_cards: int = 8,
    title: str = "",
) -> list[GeneratedCard]:
    """Generate flashcards from article text using the configured AI provider."""
    if not settings.has_ai or not text.strip():
        return []

    provider = settings.ai_provider
    body_text = _truncate(text)
    user_prompt = (
        f"Article title: {title or '(untitled)'}\n\n"
        f"Article content:\n{body_text}\n\n"
        f"Generate up to {max_cards} flashcards. Return only the JSON array."
    )

    try:
        if provider == "ollama":
            raw = _call_ollama(user_prompt, settings)
        else:
            raw = _call_openai(user_prompt, settings)
    except Exception:
        return []

    return _parse_cards(raw)[:max_cards]


def _call_openai(user_prompt: str, settings: Settings) -> str:
    payload = {
        "model": settings.resolved_model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.3,
    }
    headers = {"Content-Type": "application/json"}
    if settings.ai_api_key:
        headers["Authorization"] = f"Bearer {settings.ai_api_key}"

    url = f"{settings.resolved_base_url}/chat/completions"
    with httpx.Client(timeout=60.0) as client:
        resp = client.post(url, json=payload, headers=headers)
        resp.raise_for_status()
        data = resp.json()
    return data["choices"][0]["message"]["content"]


def _call_ollama(user_prompt: str, settings: Settings) -> str:
    # Ollama exposes an OpenAI-compatible endpoint at /v1/chat/completions.
    # We use it for consistency, but do NOT send Ollama-native 'format: json'
    # because that is not a standard OpenAI Chat Completions parameter.
    payload = {
        "model": settings.ollama_model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.3,
        "stream": False,
    }
    url = f"{settings.ollama_base_url.rstrip('/')}/v1/chat/completions"
    with httpx.Client(timeout=120.0) as client:
        resp = client.post(url, json=payload)
        # Fall back to native API if the OpenAI shim isn't enabled.
        if resp.status_code == 404:
            return _call_ollama_native(user_prompt, settings)
        resp.raise_for_status()
        data = resp.json()
    return data["choices"][0]["message"]["content"]


def _call_ollama_native(user_prompt: str, settings: Settings) -> str:
    payload = {
        "model": settings.ollama_model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.3,
        "stream": False,
        "format": "json",
    }
    url = f"{settings.ollama_base_url.rstrip('/')}/api/chat"
    with httpx.Client(timeout=120.0) as client:
        resp = client.post(url, json=payload)
        resp.raise_for_status()
        data = resp.json()
    return data["message"]["content"]