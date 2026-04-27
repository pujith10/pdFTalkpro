from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from langchain_core.documents import Document


@dataclass
class ExtractedPage:
    page: int
    text: str
    source: str
    ocr_segments: list[str] = field(default_factory=list)


@dataclass
class ProcessedDocument:
    filename: str
    file_path: Path
    pages: list[ExtractedPage]
    chunks: list[Document]
    index_path: Path
    health: dict[str, Any]


@dataclass
class AnswerPayload:
    question: str
    answer: str
    sources: list[dict[str, Any]]
    confidence: float
    suggestions: list[str]
