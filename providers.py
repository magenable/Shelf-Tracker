"""Provider adapters — one function per platform, all returning AnswerResult.

Each adapter isolates a drift point: if a provider renames a parameter or
reshapes citations, only that one function changes. Verify all three against
current API docs before first run (see README "Known drift points").
"""

from __future__ import annotations

import os
import time
from dataclasses import dataclass, field


@dataclass
class AnswerResult:
    platform: str
    question_id: str
    question: str
    answer: str
    sources: list = field(default_factory=list)
    error: str = ""


def _dedupe(urls: list) -> list:
    seen, out = set(), []
    for u in urls:
        if u and u not in seen:
            seen.add(u)
            out.append(u)
    return out


# --------------------------------------------------------------------------
# OpenAI (stands in for ChatGPT) — Responses API with the web-search tool
# --------------------------------------------------------------------------
def ask_openai(question_id: str, question: str, model: str) -> AnswerResult:
    from openai import OpenAI

    client = OpenAI()  # OPENAI_API_KEY
    resp = client.responses.create(
        model=model,
        tools=[{"type": "web_search"}],  # DRIFT: may be "web_search_preview"
        input=question,
    )
    text = getattr(resp, "output_text", "") or ""

    # Citations arrive as url_citation annotations on message content parts.
    sources = []
    for item in getattr(resp, "output", []) or []:
        if getattr(item, "type", "") != "message":
            continue
        for part in getattr(item, "content", []) or []:
            for ann in getattr(part, "annotations", []) or []:
                if getattr(ann, "type", "") == "url_citation":
                    sources.append(getattr(ann, "url", ""))
    return AnswerResult("chatgpt", question_id, question, text, _dedupe(sources))


# --------------------------------------------------------------------------
# Perplexity — Sonar chat completions, citations included in the response
# --------------------------------------------------------------------------
def ask_perplexity(question_id: str, question: str, model: str) -> AnswerResult:
    import requests

    r = requests.post(
        "https://api.perplexity.ai/chat/completions",
        headers={"Authorization": f"Bearer {os.environ['PERPLEXITY_API_KEY']}"},
        json={"model": model, "messages": [{"role": "user", "content": question}]},
        timeout=120,
    )
    r.raise_for_status()
    data = r.json()
    text = data["choices"][0]["message"]["content"]
    # DRIFT: field is "citations" (list of URLs) or "search_results" (dicts).
    sources = data.get("citations") or [
        s.get("url", "") for s in data.get("search_results", [])
    ]
    return AnswerResult("perplexity", question_id, question, text, _dedupe(sources))


# --------------------------------------------------------------------------
# Gemini — google-genai SDK with Google Search grounding
# --------------------------------------------------------------------------
def ask_gemini(question_id: str, question: str, model: str) -> AnswerResult:
    from google import genai
    from google.genai import types

    client = genai.Client()  # GEMINI_API_KEY
    resp = client.models.generate_content(
        model=model,
        contents=question,
        config=types.GenerateContentConfig(
            tools=[types.Tool(google_search=types.GoogleSearch())]
        ),
    )
    text = getattr(resp, "text", "") or ""

    # DRIFT: grounding metadata shape. Gemini citations are often sparse —
    # an empty list here is normal, not a bug (see playbook Stage 2).
    sources = []
    try:
        chunks = resp.candidates[0].grounding_metadata.grounding_chunks or []
        sources = [c.web.uri for c in chunks if getattr(c, "web", None)]
    except (AttributeError, IndexError, TypeError):
        pass
    return AnswerResult("gemini", question_id, question, text, _dedupe(sources))


ADAPTERS = {
    "chatgpt": ask_openai,
    "perplexity": ask_perplexity,
    "gemini": ask_gemini,
}


def ask(platform: str, question_id: str, question: str, model: str,
        max_retries: int = 3, delay: float = 2.0) -> AnswerResult:
    """Call one platform with retry + backoff. Never raises; errors are logged
    into the result so a single flaky call can't kill a 140-run batch."""
    fn = ADAPTERS[platform]
    last_err = ""
    for attempt in range(1, max_retries + 1):
        try:
            return fn(question_id, question, model)
        except Exception as e:  # noqa: BLE001 — batch resilience by design
            last_err = f"{type(e).__name__}: {e}"
            time.sleep(delay * attempt)
    return AnswerResult(platform, question_id, question, "", [], error=last_err)
