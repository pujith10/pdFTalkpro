from __future__ import annotations

from pathlib import Path

from core.chunker import chunk_pages
from core.embedder import build_index
from core.extractor import DocumentExtractor
from core.health_score import compute_health_score
from core.models import ProcessedDocument
from core.settings import settings


class DocumentPipeline:
    def __init__(self, enable_ocr: bool | None = None) -> None:
        self.extractor = DocumentExtractor(enable_ocr=settings.enable_ocr if enable_ocr is None else enable_ocr)

    def process_file(self, file_path: str | Path) -> ProcessedDocument:
        path = Path(file_path)
        suffix = path.suffix.lower()
        
        if suffix == ".pdf":
            pages = self.extractor.extract_pdf(path)
        elif suffix == ".docx":
            pages = self.extractor.extract_docx(path)
        elif suffix == ".pptx":
            pages = self.extractor.extract_pptx(path)
        else:
            raise ValueError(f"Unsupported file format: {suffix}")

        return self._create_processed_doc(pages, path.name, path)

    def process_url(self, url: str) -> ProcessedDocument:
        pages = self.extractor.extract_url(url)
        # Use a safe name for the index based on the URL
        safe_name = "".join(c if c.isalnum() else "_" for c in url[-50:])
        return self._create_processed_doc(pages, url, Path(safe_name))

    def _create_processed_doc(self, pages: list, source_name: str, file_path: Path) -> ProcessedDocument:
        chunks = chunk_pages(pages)
        index_path = settings.index_dir / f"{file_path.stem}_index"
        index = build_index(chunks, index_path)
        health = compute_health_score(pages)
        return ProcessedDocument(
            filename=source_name,
            file_path=file_path,
            pages=pages,
            chunks=chunks,
            index_path=index_path,
            health=health,
        )

    def process_uploaded_bytes(self, filename: str, raw: bytes, upload_dir: Path) -> ProcessedDocument:
        upload_dir.mkdir(parents=True, exist_ok=True)
        file_path = upload_dir / filename
        file_path.write_bytes(raw)
        return self.process_file(file_path)
