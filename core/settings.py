from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


@dataclass
class Settings:
    data_dir: Path = Path(os.getenv("PDFTALK_DATA_DIR", ".pdftalk_data"))
    index_dir: Path = Path(os.getenv("PDFTALK_INDEX_DIR", ".pdftalk_data/indexes"))
    report_dir: Path = Path(os.getenv("PDFTALK_REPORT_DIR", ".pdftalk_data/reports"))
    template_dir: Path = Path(os.getenv("PDFTALK_TEMPLATE_DIR", "templates"))
    ollama_model: str = os.getenv("OLLAMA_MODEL", "llama3")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    enable_ocr: bool = os.getenv("ENABLE_OCR", "true").lower() == "true"
    enable_supabase: bool = os.getenv("ENABLE_SUPABASE", "false").lower() == "true"
    supabase_url: str | None = os.getenv("SUPABASE_URL")
    supabase_key: str | None = os.getenv("SUPABASE_KEY")
    openai_api_key: str | None = os.getenv("OPENAI_API_KEY")

    def ensure_dirs(self) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.index_dir.mkdir(parents=True, exist_ok=True)
        self.report_dir.mkdir(parents=True, exist_ok=True)
        self.template_dir.mkdir(parents=True, exist_ok=True)


settings = Settings()
settings.ensure_dirs()
