from __future__ import annotations

from statistics import mean

from core.models import ExtractedPage


def compute_health_score(pages: list[ExtractedPage]) -> dict:
    if not pages:
        return {
            "score": 0.0,
            "text_completeness": 0.0,
            "ocr_coverage": 0.0,
            "warnings": ["No extractable pages found."],
        }

    text_lengths = [len(page.text.strip()) for page in pages]
    text_completeness = sum(1 for length in text_lengths if length > 50) / len(text_lengths)
    ocr_pages = sum(1 for page in pages if page.ocr_segments)
    ocr_coverage = ocr_pages / len(pages)
    average_length = mean(text_lengths) if text_lengths else 0

    warnings: list[str] = []
    if text_completeness < 0.6:
        warnings.append("Many pages have limited extracted text.")
    if average_length < 200:
        warnings.append("Document appears sparse; OCR or scan quality may be low.")
    if ocr_pages == 0:
        warnings.append("No OCR-derived visual content detected.")

    score = min(1.0, max(0.0, (text_completeness * 0.75) + (ocr_coverage * 0.25)))
    return {
        "score": round(score, 2),
        "text_completeness": round(text_completeness, 2),
        "ocr_coverage": round(ocr_coverage, 2),
        "warnings": warnings,
    }
