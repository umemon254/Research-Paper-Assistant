"""
Unified LLM client. Supports Groq, Gemini, and DeepSeek (all with free
tiers, though DeepSeek's is a one-time token grant rather than an ongoing
free tier - see README), with automatic fallback between whichever ones
have a key configured, or an offline stub if none are set.

FALLBACK BEHAVIOR:
  LLM_PROVIDER in .env sets which provider is tried FIRST. If that call
  fails for any reason (bad/expired key, rate limit, deprecated model,
  network issue, out of free credits) the OTHER configured providers are
  tried next, in a fixed order. This only helps if more than one provider's
  API key is actually set in .env - a single configured provider just runs
  normally with no fallback possible.

MODEL NOTES (verified current as of July 2026):
  - Groq deprecated "llama-3.1-8b-instant" on 2026-06-17. This client uses
    "openai/gpt-oss-20b", Groq's official recommended replacement.
  - Gemini's "gemini-1.5-flash" and "gemini-2.0-flash" are both shut down.
    This client uses "gemini-flash-latest", Google's rolling alias for the
    current recommended free-tier Flash model.
  - DeepSeek's "deepseek-chat"/"deepseek-reasoner" aliases are deprecated
    2026-07-24. This client uses "deepseek-v4-flash" directly. DeepSeek is
    OpenAI-API-compatible, same request/response shape as Groq.
  Check the relevant provider's docs if any of these are deprecated again:
    - https://console.groq.com/docs/models
    - https://ai.google.dev/gemini-api/docs/models
    - https://api-docs.deepseek.com/quick_start/pricing/
"""

import requests
from app.config import GROQ_API_KEY, GEMINI_API_KEY, DEEPSEEK_API_KEY, LLM_PROVIDER

GROQ_MODEL = "openai/gpt-oss-20b"
GEMINI_MODEL = "gemini-flash-latest"
DEEPSEEK_MODEL = "deepseek-v4-flash"

# Internal sentinel prefix used to detect a provider-call failure reliably,
# without fragile string-matching against real LLM output.
_FAIL = "\x00LLM_FAILURE\x00"

_ALL_PROVIDERS = ["groq", "gemini", "deepseek"]

_KEYS = {
    "groq": GROQ_API_KEY,
    "gemini": GEMINI_API_KEY,
    "deepseek": DEEPSEEK_API_KEY,
}


def call_llm(prompt: str, max_tokens: int = 800) -> str:
    # Try the configured primary first, then the rest in a fixed order.
    primary = LLM_PROVIDER if LLM_PROVIDER in _ALL_PROVIDERS else "groq"
    order = [primary] + [p for p in _ALL_PROVIDERS if p != primary]

    attempted = []
    last_error = None

    for provider in order:
        if not _KEYS.get(provider):
            continue  # no key configured for this provider, skip it

        if provider == "groq":
            result = _call_groq(prompt, max_tokens)
        elif provider == "gemini":
            result = _call_gemini(prompt, max_tokens)
        else:
            result = _call_deepseek(prompt, max_tokens)

        attempted.append(provider)
        if not result.startswith(_FAIL):
            return result
        last_error = result[len(_FAIL):]

    if not attempted:
        return _offline_stub()

    if len(attempted) == 1:
        return last_error

    return (
        f"[All configured providers failed. Tried: {', '.join(attempted)}.] "
        f"Last error: {last_error}"
    )


def _call_groq(prompt: str, max_tokens: int) -> str:
    return _call_openai_compatible(
        url="https://api.groq.com/openai/v1/chat/completions",
        api_key=GROQ_API_KEY,
        model=GROQ_MODEL,
        prompt=prompt,
        max_tokens=max_tokens,
        provider_name="Groq",
        docs_url="https://console.groq.com/docs/models",
    )


def _call_deepseek(prompt: str, max_tokens: int) -> str:
    return _call_openai_compatible(
        url="https://api.deepseek.com/chat/completions",
        api_key=DEEPSEEK_API_KEY,
        model=DEEPSEEK_MODEL,
        prompt=prompt,
        max_tokens=max_tokens,
        provider_name="DeepSeek",
        docs_url="https://api-docs.deepseek.com/quick_start/pricing/",
    )


def _call_openai_compatible(url, api_key, model, prompt, max_tokens, provider_name, docs_url) -> str:
    """Groq and DeepSeek both expose an OpenAI-compatible chat completions API."""
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
    }
    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=30)
        if resp.status_code in (401, 403):
            return _FAIL + f"{provider_name} rejected the API key ({resp.status_code})."
        if resp.status_code == 429:
            return _FAIL + f"{provider_name} rate limit or quota exceeded (429)."
        if resp.status_code == 404:
            return _FAIL + f"{provider_name} model '{model}' not found (404) - check {docs_url}."
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]
    except requests.exceptions.ConnectionError:
        return _FAIL + f"Could not reach {provider_name}'s API."
    except Exception as e:
        return _FAIL + f"{provider_name} call failed: {e}"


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
            return _FAIL + "Gemini rejected the API key."
        if resp.status_code == 429:
            return _FAIL + "Gemini rate limit hit (429)."
        if resp.status_code == 404:
            return (
                _FAIL + f"Gemini model '{GEMINI_MODEL}' not found (404) - check "
                "https://ai.google.dev/gemini-api/docs/models."
            )
        resp.raise_for_status()
        data = resp.json()
        return data["candidates"][0]["content"]["parts"][0]["text"]
    except requests.exceptions.ConnectionError:
        return _FAIL + "Could not reach generativelanguage.googleapis.com."
    except Exception as e:
        return _FAIL + f"Gemini call failed: {e}"


def _offline_stub() -> str:
    return (
        "[OFFLINE MODE - no LLM_PROVIDER configured]\n"
        "Set GROQ_API_KEY, GEMINI_API_KEY, and/or DEEPSEEK_API_KEY in your "
        ".env file to get real AI-generated output."
    )
