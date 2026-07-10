from __future__ import annotations

import json
from typing import Any

from openai import OpenAI

from app.core.config import get_settings
from app.utils.json_utils import extract_json_object


settings = get_settings()


def _client() -> OpenAI | None:
    if not settings.openai_api_key:
        return None
    return OpenAI(api_key=settings.openai_api_key)


def call_llm(prompt: str) -> str:
    """Unified LLM text call. Agents must use this instead of calling SDK directly."""
    client = _client()
    if client is None:
        return ""
    response = client.responses.create(
        model=settings.openai_model,
        input=prompt,
    )
    return response.output_text


def call_llm_json(prompt: str) -> dict[str, Any]:
    """Call LLM and parse JSON. On parse failure, ask the model to repair once."""
    raw = call_llm(prompt)
    if not raw:
        return {}
    try:
        return extract_json_object(raw)
    except Exception:
        repair_prompt = (
            "请把下面内容修复为严格 JSON 对象，只输出 JSON，不要解释：\n\n"
            f"{raw}"
        )
        repaired = call_llm(repair_prompt)
        if not repaired:
            return {}
        try:
            return extract_json_object(repaired)
        except Exception:
            return {"raw": raw, "parse_error": True}


def dumps_for_prompt(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2)

