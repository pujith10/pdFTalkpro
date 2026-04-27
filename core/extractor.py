from __future__ import annotations

import io
from pathlib import Path
from typing import Iterable

import fitz
try:
    from docx import Document
except ImportError:
    Document = None

try:
    from pptx import Presentation
except ImportError:
    Presentation = None

import requests
from bs4 import BeautifulSoup

from core.models import ExtractedPage

try:
    import easyocr
except Exception:  # pragma: no cover
    easyocr = None


class DocumentExtractor:
    def __init__(self, enable_ocr: bool = True, languages: Iterable[str] | None = None) -> None:
        self.enable_ocr = enable_ocr and easyocr is not None
        self.languages = list(languages or ["en"])
        self._ocr_reader = None

    @property
    def ocr_reader(self):
        if not self.enable_ocr:
            return None
        if self._ocr_reader is None:
            self._ocr_reader = easyocr.Reader(self.languages)
        return self._ocr_reader

    def extract_pdf(self, file_path: str | Path) -> list[ExtractedPage]:
        path = Path(file_path)
        doc = fitz.open(path)
        pages: list[ExtractedPage] = []
        try:
            for page_num, page in enumerate(doc, start=1):
                text = page.get_text("text").strip()
                ocr_segments = self._extract_images_pdf(doc, page, page_num)
                merged = "\n\n".join(filter(None, [text, *ocr_segments])).strip()
                pages.append(
                    ExtractedPage(
                        page=page_num,
                        text=merged,
                        source=path.name,
                        ocr_segments=ocr_segments,
                    )
                )
        finally:
            doc.close()
        return pages

    def _extract_images_pdf(self, doc: fitz.Document, page: fitz.Page, page_num: int) -> list[str]:
        if not self.enable_ocr or self.ocr_reader is None:
            return []

        captions: list[str] = []
        for image in page.get_images(full=True):
            xref = image[0]
            base_image = doc.extract_image(xref)
            image_bytes = base_image.get("image")
            if not image_bytes:
                continue
            try:
                result = self.ocr_reader.readtext(image_bytes, detail=0)
            except Exception:
                continue
            content = " ".join(result).strip()
            if content:
                captions.append(f"Figure on page {page_num}: {content}")
        return captions

    def extract_pdf_bytes(self, filename: str, raw: bytes) -> list[ExtractedPage]:
        temp_doc = fitz.open(stream=io.BytesIO(raw), filetype="pdf")
        path = Path(filename)
        pages: list[ExtractedPage] = []
        try:
            for page_num, page in enumerate(temp_doc, start=1):
                text = page.get_text("text").strip()
                ocr_segments = self._extract_images_pdf(temp_doc, page, page_num)
                merged = "\n\n".join(filter(None, [text, *ocr_segments])).strip()
                pages.append(
                    ExtractedPage(
                        page=page_num,
                        text=merged,
                        source=path.name,
                        ocr_segments=ocr_segments,
                    )
                )
        finally:
            temp_doc.close()
        return pages

    def extract_docx(self, file_path: str | Path) -> list[ExtractedPage]:
        if Document is None:
            raise ImportError("python-docx is required for docx extraction")
        
        path = Path(file_path)
        doc = Document(path)
        return self._process_docx_obj(doc, path.name)

    def extract_docx_bytes(self, filename: str, raw: bytes) -> list[ExtractedPage]:
        if Document is None:
            raise ImportError("python-docx is required for docx extraction")
        
        doc = Document(io.BytesIO(raw))
        return self._process_docx_obj(doc, filename)

    def _process_docx_obj(self, doc: Document, source_name: str) -> list[ExtractedPage]:
        pages: list[ExtractedPage] = []
        full_text = []
        
        # Docx doesn't have native pages, so we'll group by paragraph density.
        # For simplicity, let's treat every 15 paragraphs as a "page" or use reasonable breaks.
        current_page_text = []
        para_count = 0
        page_num = 1
        
        for para in doc.paragraphs:
            if para.text.strip():
                current_page_text.append(para.text)
                para_count += 1
            
            # Artificial page break every 15 paragraphs
            if para_count >= 15:
                pages.append(ExtractedPage(
                    page=page_num,
                    text="\n".join(current_page_text),
                    source=source_name,
                    ocr_segments=[] # Docx image extraction is complex, skipping for now
                ))
                current_page_text = []
                para_count = 0
                page_num += 1
        
        # Add remaining text as the last page
        if current_page_text:
            pages.append(ExtractedPage(
                page=page_num,
                text="\n".join(current_page_text),
                source=source_name,
                ocr_segments=[]
            ))
            
        return pages

    def extract_pptx(self, file_path: str | Path) -> list[ExtractedPage]:
        if Presentation is None:
            raise ImportError("python-pptx is required for pptx extraction")
        
        path = Path(file_path)
        prs = Presentation(path)
        return self._process_pptx_obj(prs, path.name)

    def extract_pptx_bytes(self, filename: str, raw: bytes) -> list[ExtractedPage]:
        if Presentation is None:
            raise ImportError("python-pptx is required for pptx extraction")
        
        prs = Presentation(io.BytesIO(raw))
        return self._process_pptx_obj(prs, filename)

    def _process_pptx_obj(self, prs: Presentation, source_name: str) -> list[ExtractedPage]:
        pages: list[ExtractedPage] = []
        for i, slide in enumerate(prs.slides, start=1):
            text_runs = []
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    text_runs.append(shape.text)
            
            # Add speaker notes if present
            if slide.has_notes_slide:
                notes = slide.notes_slide.notes_text_frame.text
                if notes.strip():
                    text_runs.append(f"\nNotes: {notes}")
            
            pages.append(ExtractedPage(
                page=i,
                text="\n".join(text_runs).strip(),
                source=source_name,
                ocr_segments=[]
            ))
        return pages

    def extract_url(self, url: str) -> list[ExtractedPage]:
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
        }
        try:
            response = requests.get(url, headers=headers, timeout=15)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, "html.parser")
            
            # Remove non-content elements
            for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
                tag.decompose()

            # Get main body if possible, otherwise whole page
            content_area = soup.find("main") or soup.find("article") or soup.body
            if not content_area:
                content_area = soup

            text = content_area.get_text(separator="\n", strip=True)
            
            # Break into chunks of ~2000 chars to simulate pages
            lines = [line.strip() for line in text.splitlines() if line.strip()]
            chunks = []
            current_chunk = []
            current_len = 0
            
            for line in lines:
                if current_len + len(line) > 2000:
                    chunks.append("\n".join(current_chunk))
                    current_chunk = [line]
                    current_len = len(line)
                else:
                    current_chunk.append(line)
                    current_len += len(line)
            
            if current_chunk:
                chunks.append("\n".join(current_chunk))
            
            pages = []
            for i, chunk in enumerate(chunks, start=1):
                pages.append(ExtractedPage(
                    page=i,
                    text=chunk,
                    source=url,
                    ocr_segments=[]
                ))
            return pages
        except Exception as e:
            raise Exception(f"Failed to extract from URL {url}: {str(e)}")
