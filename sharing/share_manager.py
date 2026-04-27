from __future__ import annotations

import json
import uuid
from pathlib import Path

from core.settings import settings
from sharing.supabase_client import get_supabase_client


def save_insight(query: str, answer: str, sources: list, public: bool = True) -> str:
    share_id = str(uuid.uuid4())[:8]
    payload = {
        "id": share_id,
        "query": query,
        "answer": answer,
        "sources": sources,
        "pdf_names": sorted({source.get("source") for source in sources if source.get("source")}),
        "public": public,
    }
    client = get_supabase_client()
    if client is not None:
        client.table("insights").insert(payload).execute()
        return f"https://pdftalk.app/share/{share_id}"

    fallback = settings.data_dir / "shared_insights.jsonl"
    fallback.parent.mkdir(parents=True, exist_ok=True)
    with fallback.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(payload) + "\n")
    return str(Path(fallback).resolve()) + f"#{share_id}"
