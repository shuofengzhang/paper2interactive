from __future__ import annotations

import json
from typing import Any
import requests

from .config import load_llm_config


def enrich_sections_with_llm(paper: dict[str, Any]) -> dict[str, Any]:
    cfg = load_llm_config()
    if not cfg.api_key:
        raise RuntimeError("P2I_LLM_API_KEY is required when --use-llm is enabled")

    prompt = {
        "task": "Improve section summaries and extract 3 key points per section.",
        "constraints": [
            "Return strict JSON only",
            "Do not invent citations",
            "Keep grounded in provided text",
        ],
        "paper": {
            "title": paper.get("title", ""),
            "abstract": paper.get("abstract", ""),
            "sections": [
                {"id": s["id"], "heading": s["heading"], "body": s["body"][:5000], "summary": s.get("summary", "")}
                for s in paper.get("sections", [])
            ],
        },
        "output_schema": {
            "sections": [
                {
                    "id": "sec-1",
                    "summary": "short grounded summary",
                    "key_points": ["point1", "point2", "point3"],
                }
            ]
        },
    }

    resp = requests.post(
        f"{cfg.base_url}/chat/completions",
        headers={"Authorization": f"Bearer {cfg.api_key}", "Content-Type": "application/json"},
        json={
            "model": cfg.model,
            "temperature": 0.1,
            "messages": [
                {"role": "system", "content": "You are a precise scientific editor. Return JSON only."},
                {"role": "user", "content": json.dumps(prompt, ensure_ascii=False)},
            ],
            "response_format": {"type": "json_object"},
        },
        timeout=120,
    )
    resp.raise_for_status()
    content = resp.json()["choices"][0]["message"]["content"]
    parsed = json.loads(content)

    by_id = {s["id"]: s for s in parsed.get("sections", [])}
    for s in paper.get("sections", []):
        upd = by_id.get(s["id"])
        if not upd:
            continue
        if upd.get("summary"):
            s["summary"] = upd["summary"]
        if upd.get("key_points"):
            s["key_points"] = upd["key_points"]

    return paper
