from __future__ import annotations

"""Persona base class + evidence-gate validator.

Every specialist inherits this and overrides `prompt_name`. The base:
  1. Loads the system prompt from `autotrade/llm/prompts/<name>.md`.
  2. Serialises the tool_bundle into a compact user message with `tool_call_id`s.
  3. Calls DeepSeek with `response_format={"type": "json_object"}`.
  4. Parses + validates the JSON (evidence-gate: every numeric token in rationale
     must be paired with at least one citation).
  5. Returns a normalised SpecialistVerdict.

If any step fails, returns a zero-confidence verdict with a `parse_error` flag.
"""

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

import os

from autotrade.config import CONFIG_DIR, DEEPSEEK_MODEL_CHAT
from autotrade.llm.client import chat


def _resolve_persona_model(display_name: str, default: str) -> str:
    """Allow per-persona model override via:
       1. env var AUTOTRADE_PERSONA_MODEL_<NAME> (e.g. AUTOTRADE_PERSONA_MODEL_FUNDAMENTAL=gpt-5.4-mini)
       2. env var AUTOTRADE_DEFAULT_MODEL (fallback for all personas)
       3. YAML config at config/persona_models.yaml
       4. default arg (usually deepseek-chat)
    """
    env_specific = os.getenv(f"AUTOTRADE_PERSONA_MODEL_{display_name.upper()}")
    if env_specific:
        return env_specific
    env_default = os.getenv("AUTOTRADE_DEFAULT_MODEL")
    if env_default:
        return env_default
    try:
        import yaml
        cfg_path = CONFIG_DIR / "persona_models.yaml"
        if cfg_path.exists():
            data = yaml.safe_load(cfg_path.read_text(encoding="utf-8")) or {}
            if display_name in data:
                return str(data[display_name])
    except Exception:
        pass
    return default

_PROMPTS_DIR = Path(__file__).resolve().parents[1] / "llm" / "prompts"
_NUMBER_RE = re.compile(r"[-+]?\d+(?:\.\d+)?")


@dataclass
class SpecialistVerdict:
    name: str
    signal: float            # -1 to +1
    confidence: float        # 0 to 1
    evidence_citations: list[str] = field(default_factory=list)
    rationale: str = ""
    flags: list[str] = field(default_factory=list)
    raw: dict = field(default_factory=dict)
    model: str = ""

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "signal": self.signal,
            "confidence": self.confidence,
            "evidence_citations": self.evidence_citations,
            "rationale": self.rationale,
            "flags": self.flags,
            "model": self.model,
        }


def _load_prompt(name: str) -> str:
    path = _PROMPTS_DIR / f"{name}.md"
    return path.read_text(encoding="utf-8")


def _truncate(obj, limit: int = 4000) -> str:
    s = json.dumps(obj, default=str)
    if len(s) <= limit:
        return s
    return s[:limit] + f"... [TRUNCATED {len(s) - limit} chars]"


def _validate(d: dict, name: str) -> tuple[bool, list[str]]:
    """Return (ok, reasons). Evidence-gate: rationale with numeric tokens needs citations."""
    problems: list[str] = []
    for key in ("signal", "confidence"):
        if key not in d:
            problems.append(f"missing {key}")
        else:
            try:
                float(d[key])
            except Exception:
                problems.append(f"{key} not numeric")

    rationale = d.get("rationale", "") or ""
    citations = d.get("evidence_citations") or []
    numeric_tokens = _NUMBER_RE.findall(rationale)
    if numeric_tokens and not citations:
        problems.append("evidence_gate: rationale has numeric claims but no citations")

    if isinstance(citations, list):
        for c in citations:
            if not isinstance(c, str) or not c.startswith("tc_"):
                problems.append(f"bad citation id: {c!r}")
    else:
        problems.append("evidence_citations must be a list")

    return (len(problems) == 0, problems)


class Persona:
    prompt_name: str = ""   # override
    display_name: str = ""  # override

    def __init__(self, ticker: str, tool_bundle: dict, extras: dict | None = None,
                 *, model: str | None = None, temperature: float = 0.3):
        self.ticker = ticker
        self.tool_bundle = tool_bundle  # {tool_call_id: result_dict}
        self.extras = extras or {}
        # Resolve model via env/config override; default DeepSeek.
        self.model = _resolve_persona_model(self.display_name, model or DEEPSEEK_MODEL_CHAT)
        self.temperature = temperature

    def _system_prompt(self) -> str:
        return _load_prompt(self.prompt_name)

    def _user_prompt(self) -> str:
        bundle_lines = []
        for cid, payload in self.tool_bundle.items():
            bundle_lines.append(f"### {cid}\n{_truncate(payload)}")
        extras_block = (
            f"\n### CONTEXT (reference only; NOT citable)\n{_truncate(self.extras)}"
            if self.extras else ""
        )
        return (
            f"Ticker: {self.ticker}\n\n"
            f"Tool bundle — cite these IDs (they all begin with 'tc_') in your evidence_citations:\n"
            + "\n\n".join(bundle_lines)
            + extras_block
            + "\n\nSTRICT RULE: evidence_citations must ONLY contain tool_call_ids that begin with 'tc_'. "
              "The CONTEXT block is for your reference — you cannot cite it.\n"
              "Return STRICT JSON per the schema in the system prompt."
        )

    def run(self) -> SpecialistVerdict:
        messages = [
            {"role": "system", "content": self._system_prompt()},
            {"role": "user", "content": self._user_prompt()},
        ]
        try:
            resp = chat(
                messages=messages,
                model=self.model,
                temperature=self.temperature,
                response_format={"type": "json_object"},
                tag=self.display_name.lower(),
            )
            d = json.loads(resp.content)
        except RuntimeError as e:
            # LLM client surfaced a fatal error (e.g. 402 Insufficient Balance).
            # Re-raise so the replay loop aborts instead of filling runs with
            # silently-zero specialists.
            if "402" in str(e) or "Insufficient" in str(e):
                raise
            return SpecialistVerdict(
                name=self.display_name, signal=0.0, confidence=0.0,
                rationale=f"parse failure: {e}",
                flags=["parse_error"], raw={}, model=self.model,
            )
        except Exception as e:
            return SpecialistVerdict(
                name=self.display_name, signal=0.0, confidence=0.0,
                rationale=f"parse failure: {e}",
                flags=["parse_error"], raw={}, model=self.model,
            )

        ok, problems = _validate(d, self.display_name)
        flags = list(d.get("flags", []) or [])
        if not ok:
            flags.append("evidence_gate_fail")

        try:
            signal = float(d.get("signal", 0.0))
        except Exception:
            signal = 0.0
        try:
            confidence = float(d.get("confidence", 0.0))
        except Exception:
            confidence = 0.0
        # On gate failure, zero out confidence.
        if not ok:
            confidence = 0.0

        return SpecialistVerdict(
            name=self.display_name,
            signal=max(-1.0, min(1.0, signal)),
            confidence=max(0.0, min(1.0, confidence)),
            evidence_citations=list(d.get("evidence_citations", []) or []),
            rationale=str(d.get("rationale", ""))[:500],
            flags=flags + (problems if not ok else []),
            raw=d,
            model=resp.model if ok else self.model,
        )
