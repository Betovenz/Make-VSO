# -*- coding: utf-8 -*-
"""OpenRouter API integration with automatic free-model discovery and fallback."""

import json
import re
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen

OPENROUTER_CHAT_URL = "https://openrouter.ai/api/v1/chat/completions"
OPENROUTER_MODELS_URL = "https://openrouter.ai/api/v1/models"
_MODELS_CACHE_TTL = 15 * 60  # 15 minutes
_MODELS_CACHE = {"models": None, "at": 0.0}

# Curated + full free text models from OpenRouter (/api/v1/models pricing.prompt == 0 & completion == 0)
FREE_OPENROUTER_MODELS = [
    {"id": "openrouter/free", "name": "Free Models Router (สุ่มโมเดลฟรีที่ดีที่สุดอัตโนมัติ • แนะนำ)", "context_length": 200000},
    {"id": "google/gemma-4-31b-it:free", "name": "Google: Gemma 4 31B (free)", "context_length": 262144},
    {"id": "google/gemma-4-26b-a4b-it:free", "name": "Google: Gemma 4 26B A4B (free)", "context_length": 262144},
    {"id": "nvidia/nemotron-3-ultra-550b-a55b:free", "name": "NVIDIA: Nemotron 3 Ultra 550B (free)", "context_length": 1000000},
    {"id": "nvidia/nemotron-3.5-super-vl:free", "name": "NVIDIA: Nemotron 3.5 Super VL (free)", "context_length": 1000000},
    {"id": "nvidia/nemotron-3.5-lightning:free", "name": "NVIDIA: Nemotron 3.5 Lightning (free)", "context_length": 1000000},
    {"id": "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free", "name": "NVIDIA: Nemotron 3 Nano Omni 30B (free)", "context_length": 256000},
    {"id": "inclusionai/ling-3.2-flash:free", "name": "inclusionAI: Ling 3.2 Flash (free)", "context_length": 1048576},
    {"id": "baidu/ernie-5.5-flash-preview:free", "name": "Baidu: ERNIE-5.5-Flash-Preview (free)", "context_length": 1024000},
    {"id": "thinkingmachines/inkling-2-small:free", "name": "Thinking Machines: Inkling 2 Small (free)", "context_length": 1048576},
    {"id": "liquid/lfm-3-1.7b:free", "name": "LiquidAI: LFM3-1.7B (free)", "context_length": 262144},
    {"id": "particle-ai/particle-1:free", "name": "Particle AI: Particle-1 (free)", "context_length": 1048576},
    {"id": "recursive/flint-v1.0:free", "name": "Recursive: Flint (free)", "context_length": 262144},
    {"id": "dots-studio/dots-3-note-preview:free", "name": "Dots Studio: Dots3-Note Preview (free)", "context_length": 512000},
    {"id": "cohere/north-mini-code:free", "name": "Cohere: North Mini Code (free)", "context_length": 256000},
]

_FALLBACK_ORDER = [
    "openrouter/free",
    "google/gemma-4-31b-it:free",
    "nvidia/nemotron-3.5-lightning:free",
    "baidu/ernie-5.5-flash-preview:free",
    "google/gemma-4-26b-a4b-it:free",
]


def fetch_free_models(timeout=12, force=False):
    """Fetch all currently free text models from OpenRouter API (with 15-minute TTL cache)."""
    now = time.time()
    if not force and _MODELS_CACHE["models"] is not None and (now - _MODELS_CACHE["at"]) < _MODELS_CACHE_TTL:
        return list(_MODELS_CACHE["models"])
    try:
        req = Request(
            OPENROUTER_MODELS_URL,
            headers={"User-Agent": "MakeVSO/1.0", "Accept": "application/json"},
        )
        with urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        items = data.get("data", [])
        free = []
        for m in items:
            pricing = m.get("pricing") or {}
            if str(pricing.get("prompt", "1")) != "0" or str(pricing.get("completion", "1")) != "0":
                continue
            out_mods = (m.get("architecture") or {}).get("output_modalities") or ["text"]
            if "text" not in out_mods:
                continue
            mid = m.get("id", "")
            # Skip audio-only/music generation models like lyria-3 for LLM text calls
            if "lyria" in mid.lower():
                continue
            free.append({
                "id": mid,
                "name": m.get("name") or mid,
                "context_length": m.get("context_length") or 0,
                "output_modalities": out_mods,
            })
        if free:
            # Put openrouter/free first, then Google, NVIDIA, and the rest alphabetically
            def sort_key(item):
                mid = item["id"]
                if mid == "openrouter/free":
                    return (0, mid)
                if mid.startswith("google/"):
                    return (1, mid)
                if mid.startswith("nvidia/"):
                    return (2, mid)
                return (3, mid)
            free.sort(key=sort_key)
            _MODELS_CACHE["models"] = list(free)
            _MODELS_CACHE["at"] = time.time()
            return free
    except Exception:
        pass
    if _MODELS_CACHE["models"] is not None:
        return list(_MODELS_CACHE["models"])
    return list(FREE_OPENROUTER_MODELS)


def _extract_json_text(text):
    """Strip markdown code fences and recover JSON object/array if wrapped in prose."""
    cleaned = re.sub(r"^```(?:json|svg|xml)?\s*|\s*```$", "", text.strip(), flags=re.I)
    try:
        return json.loads(cleaned)
    except Exception:
        pass
    # Attempt to extract outermost {...} or [...]
    for open_ch, close_ch in (("{", "}"), ("[", "]")):
        start = cleaned.find(open_ch)
        end = cleaned.rfind(close_ch)
        if start != -1 and end > start:
            try:
                return json.loads(cleaned[start : end + 1])
            except Exception:
                continue
    raise ValueError(f"OpenRouter returned invalid JSON: {cleaned[:200]}")


def _post_openrouter(api_key, payload, timeout):
    req = Request(
        OPENROUTER_CHAT_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://127.0.0.1:8765",
            "X-Title": "Make VSO",
        },
        method="POST",
    )
    try:
        with urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except HTTPError as ex:
        body = ""
        try:
            body = ex.read().decode("utf-8", errors="replace")[:400]
        except Exception:
            pass
        raise RuntimeError(f"OpenRouter HTTP {ex.code}: {body or ex}")


def openrouter_chat(api_key, model, prompt, schema=None, temperature=0.8, timeout=90, raw=False, max_tokens=None):
    """Call OpenRouter chat completions with automatic free-model fallback."""
    if not api_key:
        raise RuntimeError("ยังไม่ได้ใส่ OpenRouter API key ใน Settings")

    selected = (model or "openrouter/free").strip()
    candidates = [selected] + [m for m in _FALLBACK_ORDER if m != selected]

    final_prompt = prompt
    if not raw and schema:
        final_prompt = (
            f"{prompt}\n\n"
            "IMPORTANT: Return ONLY valid JSON matching the requested schema. "
            "Do not include markdown code fences or extra commentary."
        )

    last_err = None
    for candidate in candidates:
        payload = {
            "model": candidate,
            "messages": [{"role": "user", "content": final_prompt}],
            "temperature": temperature,
        }
        if max_tokens:
            payload["max_tokens"] = max_tokens
        if not raw:
            payload["response_format"] = {"type": "json_object"}

        for attempt in range(2):
            try:
                out = _post_openrouter(api_key, payload, timeout)
                choices = out.get("choices") or []
                if not choices:
                    err_info = (out.get("error") or {}).get("message") or "Empty response"
                    raise RuntimeError(err_info)
                text = (choices[0].get("message") or {}).get("content") or ""
                if not text.strip():
                    raise ValueError("OpenRouter returned empty content")
                if raw:
                    cleaned = re.sub(r"^```(?:svg|xml|json)?\s*|\s*```$", "", text.strip(), flags=re.I)
                    return {"text": cleaned}
                return _extract_json_text(text)
            except Exception as ex:
                last_err = ex
                msg = str(ex)
                # Some free models reject response_format; retry once without it
                if attempt == 0 and "response_format" in payload and ("400" in msg or "response_format" in msg.lower() or "json_object" in msg.lower()):
                    payload.pop("response_format", None)
                    continue
                break
        print(f"[Make VSO][OpenRouter] {candidate} notice: {last_err}")

    raise RuntimeError(f"OpenRouter ตอบกลับไม่สำเร็จ: {last_err}")
