from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass
from typing import Any

from openai import OpenAI

from autotrade.config import (
    CACHE_DIR,
    DEEPSEEK_API_KEY,
    DEEPSEEK_BASE_URL,
    DEEPSEEK_MODEL_CHAT,
    DEEPSEEK_MODEL_REASONER,
    OPENAI_API_KEY,
    OPENAI_BASE_URL,
)

LLM_CACHE_DIR = CACHE_DIR / "llm"


def _provider_for(model: str) -> str:
    """Route by model name prefix."""
    m = (model or "").lower()
    if m.startswith("gpt") or m.startswith("o1") or m.startswith("o3") or m.startswith("o4"):
        return "openai"
    return "deepseek"


def _client(model: str = DEEPSEEK_MODEL_CHAT) -> OpenAI:
    provider = _provider_for(model)
    if provider == "openai":
        if not OPENAI_API_KEY:
            raise RuntimeError("OPENAI_API_KEY is not set in .env")
        return OpenAI(api_key=OPENAI_API_KEY, base_url=OPENAI_BASE_URL)
    if not DEEPSEEK_API_KEY:
        raise RuntimeError("DEEPSEEK_KEY is not set in .env")
    return OpenAI(api_key=DEEPSEEK_API_KEY, base_url=DEEPSEEK_BASE_URL)


def _hash_request(model: str, messages: list[dict], **kwargs: Any) -> str:
    payload = json.dumps(
        {"m": model, "msg": messages, "kw": kwargs},
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(payload.encode()).hexdigest()[:32]


@dataclass
class LLMResponse:
    content: str
    model: str
    cached: bool
    prompt_tokens: int = 0
    completion_tokens: int = 0
    request_hash: str = ""


def chat(
    messages: list[dict],
    *,
    model: str = DEEPSEEK_MODEL_CHAT,
    temperature: float = 0.3,
    response_format: dict | None = None,
    use_cache: bool = True,
    tag: str | None = None,
    **kwargs: Any,
) -> LLMResponse:
    """DeepSeek chat call with on-disk caching keyed by request hash."""
    req_hash = _hash_request(
        model, messages,
        temperature=temperature,
        response_format=response_format,
        **kwargs,
    )
    cache_path = LLM_CACHE_DIR / f"{req_hash}.json"

    if use_cache and cache_path.exists():
        payload = json.loads(cache_path.read_text(encoding="utf-8"))
        # Log as cached (0 spend)
        try:
            from autotrade.llm import cost_tracker
            cost_tracker.log(
                model=payload["model"],
                prompt_tokens=payload.get("prompt_tokens", 0),
                completion_tokens=payload.get("completion_tokens", 0),
                cached=True, tag=tag,
            )
        except Exception:
            pass
        return LLMResponse(
            content=payload["content"],
            model=payload["model"],
            cached=True,
            prompt_tokens=payload.get("prompt_tokens", 0),
            completion_tokens=payload.get("completion_tokens", 0),
            request_hash=req_hash,
        )

    call_kwargs: dict[str, Any] = {
        "model": model,
        "messages": messages,
    }
    # Reasoning models (GPT-5.x, o-series) require default temperature.
    provider_preview = _provider_for(model)
    ml = (model or "").lower()
    is_reasoning = provider_preview == "openai" and (
        ml.startswith("gpt-5") or ml.startswith("o1") or ml.startswith("o3") or ml.startswith("o4") or "reasoning" in ml
    )
    if not is_reasoning:
        call_kwargs["temperature"] = temperature
    if response_format is not None:
        call_kwargs["response_format"] = response_format
    call_kwargs.update(kwargs)

    # Route to the right provider based on model name
    provider = _provider_for(model)

    # GPT-5.4-mini reasoning support: OpenAI accepts `reasoning_effort`
    if provider == "openai" and "reasoning_effort" not in call_kwargs:
        if "mini" in model.lower() or model.lower().startswith("o"):
            call_kwargs["reasoning_effort"] = kwargs.get("reasoning_effort", "low")
    try:
        resp = _client(model).chat.completions.create(**call_kwargs)
    except Exception as e:
        # HTTP 402 (Insufficient Balance) is the most common silent-failure mode —
        # surface it loudly so callers (specially replay loops) can abort early
        # instead of producing thousands of zero-signal decisions.
        msg = str(e)
        if "402" in msg or "Insufficient Balance" in msg or "insufficient_quota" in msg:
            raise RuntimeError(
                "DeepSeek API returned 402 Insufficient Balance. "
                "Top up credits at https://platform.deepseek.com/ and retry. "
                f"Original: {e}"
            ) from e
        raise
    content = resp.choices[0].message.content or ""
    usage = resp.usage

    payload = {
        "content": content,
        "model": model,
        "prompt_tokens": usage.prompt_tokens if usage else 0,
        "completion_tokens": usage.completion_tokens if usage else 0,
        "ts": int(time.time()),
    }
    cache_path.write_text(json.dumps(payload), encoding="utf-8")

    # Log as fresh (real $ spend)
    try:
        from autotrade.llm import cost_tracker
        cost_tracker.log(
            model=model,
            prompt_tokens=payload["prompt_tokens"],
            completion_tokens=payload["completion_tokens"],
            cached=False, tag=tag,
        )
    except Exception:
        pass

    return LLMResponse(
        content=content,
        model=model,
        cached=False,
        prompt_tokens=payload["prompt_tokens"],
        completion_tokens=payload["completion_tokens"],
        request_hash=req_hash,
    )


def smoke_test() -> LLMResponse:
    return chat(
        messages=[
            {"role": "system", "content": "Respond with exactly the word 'pong'."},
            {"role": "user", "content": "ping"},
        ],
        use_cache=False,
    )


if __name__ == "__main__":
    r = smoke_test()
    print(f"model={r.model} cached={r.cached} tokens={r.prompt_tokens}+{r.completion_tokens}")
    print(f"content={r.content!r}")
