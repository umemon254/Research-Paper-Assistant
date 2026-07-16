"""
Unified LLM client. Supports:
  - Groq   (LLM_PROVIDER=groq)   -> free tier, very fast
  - Gemini (LLM_PROVIDER=gemini) -> free tier, long context
  - none   (LLM_PROVIDER=none)   -> offline demo mode, no API calls, no errors

This design means the project ALWAYS runs, even with zero API keys configured,
which is important for a clean first-run / demo.

MODEL NOTES (verified current as of July 2026):
  - Groq: "llama-3.1-8b-instant" and "llama-3.3-70b-versatile" were deprecated
    by Groq on 2026-06-17. This client uses "openai/gpt-oss-20b", Groq's
    official recommended replacement (fast + free-tier eligible). If Groq
    deprecates this too in the future, check https://console.groq.com/docs/models
    and update GROQ_MODEL below - nothing else needs to change.
  - Gemini: "gemini-1.5-flash" and "gemini-2.0-flash" are both shut down.
    This client uses "gemini-flash-latest", Google's official rolling alias
    that always points at the current recommended free-tier Flash model, so
    it shouldn't need updating even as Google ships new versions.
"""

import requests
from app.config import GROQ_API_KEY, GEMINI_API_KEY, LLM_PROVIDER

GROQ_MODEL = "openai/gpt-oss-20b"
GEMINI_MODEL = "gemini-flash-latest"


def call_llm(prompt: str, max_tokens: int = 800) -> str:
    if LLM_PROVIDER == "groq" and GROQ_API_KEY:
        return _call_groq(prompt, max_tokens)
    elif LLM_PROVIDER == "gemini" and GEMINI_API_KEY:
        return _call_gemini(prompt, max_tokens)
    else:
        return _offline_stub()


def _call_groq(prompt: str, max_tokens: int) -> str:
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
    payload = {
        "model": GROQ_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "max_completion_tokens": max_tokens,
    }
    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=30)
        if resp.status_code in (401, 403):
            return (
                f"[LLM error] Groq rejected the API key ({resp.status_code}). "
                "Check GROQ_API_KEY in .env."
            )
        if resp.status_code == 404:
            return (
                f"[LLM error] Groq model '{GROQ_MODEL}' not found (404) - it may have been "
                "deprecated. Check https://console.groq.com/docs/models for the current model "
                "list and update GROQ_MODEL in app/core/llm_client.py."
            )
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]
    except requests.exceptions.ConnectionError:
        return (
            "[LLM error] Could not reach api.groq.com. Check your internet connection "
            "or firewall/network settings."
        )
    except Exception as e:
        return f"[LLM call failed: {e}]"


def _call_gemini(prompt: str, max_tokens: int) -> str:
    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
    )
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"maxOutputTokens": max_tokens},
    }
    try:
        resp = requests.post(url, json=payload, timeout=30)
        if resp.status_code in (401, 403):
            return "[LLM error] Gemini rejected the API key. Check GEMINI_API_KEY in .env."
        if resp.status_code == 404:
            return (
                f"[LLM error] Gemini model '{GEMINI_MODEL}' not found (404) - it may have "
                "been shut down. Check https://ai.google.dev/gemini-api/docs/models for the "
                "current model list and update GEMINI_MODEL in app/core/llm_client.py."
            )
        resp.raise_for_status()
        data = resp.json()
        return data["candidates"][0]["content"]["parts"][0]["text"]
    except requests.exceptions.ConnectionError:
        return (
            "[LLM error] Could not reach generativelanguage.googleapis.com. Check your "
            "internet connection or firewall/network settings."
        )
    except Exception as e:
        return f"[LLM call failed: {e}]"


def _offline_stub() -> str:
    """
    Offline/demo fallback so the app never crashes when no API key is set.
    Returns a clearly-labeled placeholder instead of a real LLM response.
    """
    return (
        "[OFFLINE MODE - no LLM_PROVIDER configured]\n"
        "Set GROQ_API_KEY or GEMINI_API_KEY in your .env file, and set "
        "LLM_PROVIDER=groq or LLM_PROVIDER=gemini, to get real AI-generated output."
    )
