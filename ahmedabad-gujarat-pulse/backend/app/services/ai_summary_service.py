"""Optional source-faithful AI summary helper with deterministic fallback."""

import logging
from typing import Optional

import httpx

from app.core.config import get_settings
from app.utils.url_safety import clean_html_text

logger = logging.getLogger("ahmedabad_gujarat_pulse.ai_summary")


def generate_faithful_summary(
    *,
    title: str,
    raw_summary: str,
    source_name: str,
    enabled: bool = True,
) -> tuple[str, list[str]]:
    """
    Produce a concise editorial summary + paragraphs grounded strictly in the fetched source excerpt.
    Never invents facts; falls back cleanly to source excerpt if no AI key is configured.
    """
    clean_desc = clean_html_text(raw_summary)
    settings = get_settings()

    if not enabled or not clean_desc:
        base_summary = clean_desc[:320] if clean_desc else title.strip()
        paragraphs = _build_attributed_paragraphs(clean_desc or title, source_name)
        return base_summary, paragraphs

    prompt = (
        "Summarize this news item into a factual 2-sentence news lead without adding any facts not present "
        "in the source text. Keep neutral journalistic tone.\n\n"
        f"Source: {source_name}\n"
        f"Headline: {title}\n"
        f"Excerpt: {clean_desc[:1200]}"
    )

    ai_text: Optional[str] = None
    if settings.OPENAI_API_KEY:
        ai_text = _call_openai(settings.OPENAI_API_KEY, settings.OPENAI_MODEL, prompt)
    elif settings.GEMINI_API_KEY:
        ai_text = _call_gemini(settings.GEMINI_API_KEY, settings.GEMINI_MODEL, prompt)

    lead = clean_html_text(ai_text) if ai_text else ""
    final_summary = (lead or clean_desc or title)[:420]
    paragraphs = _build_attributed_paragraphs(
        f"{lead}\n\n{clean_desc}" if lead and lead != clean_desc else (clean_desc or title),
        source_name,
    )
    return final_summary, paragraphs


def _build_attributed_paragraphs(body: str, source_name: str) -> list[str]:
    parts = [p.strip() for p in body.split("\n\n") if p.strip()]
    if not parts:
        parts = [body.strip()]
    if source_name:
        parts.append(f"Reported via {source_name}. Full coverage available at the original source link below.")
    return parts


def _call_openai(api_key: str, model: str, prompt: str) -> Optional[str]:
    try:
        resp = httpx.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.2,
                "max_tokens": 180,
            },
            timeout=12.0,
        )
        if resp.status_code == 200:
            data = resp.json()
            return data["choices"][0]["message"]["content"]
    except Exception as exc:
        logger.warning("OpenAI summary skipped cleanly: %s", exc)
    return None


def _call_gemini(api_key: str, model: str, prompt: str) -> Optional[str]:
    try:
        resp = httpx.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
            params={"key": api_key},
            json={"contents": [{"parts": [{"text": prompt}]}]},
            timeout=12.0,
        )
        if resp.status_code == 200:
            data = resp.json()
            return data["candidates"][0]["content"]["parts"][0]["text"]
    except Exception as exc:
        logger.warning("Gemini summary skipped cleanly: %s", exc)
    return None
