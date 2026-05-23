"""Parse ~/.claude logs for token/cost usage (best-effort, no Admin API)."""
from __future__ import annotations

import json
from pathlib import Path
from datetime import datetime, timedelta

LOG_DIR = Path.home() / ".claude" / "projects"

# Rough pricing per 1M tokens (USD). Update as needed.
PRICING = {
    "opus":   {"in": 15.0, "out": 75.0,  "cache_w": 18.75, "cache_r": 1.50},
    "sonnet": {"in": 3.0,  "out": 15.0,  "cache_w": 3.75,  "cache_r": 0.30},
    "haiku":  {"in": 0.80, "out": 4.0,   "cache_w": 1.0,   "cache_r": 0.08},
}


def _model_key(model: str) -> str:
    m = (model or "").lower()
    if "opus" in m:   return "opus"
    if "haiku" in m:  return "haiku"
    return "sonnet"


def _cost(model: str, usage: dict) -> float:
    p = PRICING[_model_key(model)]
    return (
        usage.get("input_tokens", 0)              * p["in"]      +
        usage.get("output_tokens", 0)             * p["out"]     +
        usage.get("cache_creation_input_tokens", 0) * p["cache_w"] +
        usage.get("cache_read_input_tokens", 0)     * p["cache_r"]
    ) / 1_000_000.0


def summarize(days: int = 7) -> dict:
    """Walk JSONL transcripts; sum tokens + cost in last `days`."""
    if not LOG_DIR.exists():
        return {"messages": 0, "input": 0, "output": 0, "cost": 0.0, "days": days}

    cutoff = datetime.now() - timedelta(days=days)
    total = {"messages": 0, "input": 0, "output": 0, "cache_w": 0, "cache_r": 0, "cost": 0.0}

    for jsonl in LOG_DIR.rglob("*.jsonl"):
        try:
            if datetime.fromtimestamp(jsonl.stat().st_mtime) < cutoff:
                continue
        except OSError:
            continue
        try:
            for line in jsonl.read_text(encoding="utf-8", errors="replace").splitlines():
                if not line.strip():
                    continue
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    continue
                msg = rec.get("message") or {}
                usage = msg.get("usage")
                if not usage:
                    continue
                ts = rec.get("timestamp", "")
                try:
                    if ts and datetime.fromisoformat(ts.replace("Z", "+00:00")).replace(tzinfo=None) < cutoff:
                        continue
                except ValueError:
                    pass
                model = msg.get("model", "")
                total["messages"] += 1
                total["input"]    += usage.get("input_tokens", 0)
                total["output"]   += usage.get("output_tokens", 0)
                total["cache_w"]  += usage.get("cache_creation_input_tokens", 0)
                total["cache_r"]  += usage.get("cache_read_input_tokens", 0)
                total["cost"]     += _cost(model, usage)
        except OSError:
            continue

    total["days"] = days
    return total
