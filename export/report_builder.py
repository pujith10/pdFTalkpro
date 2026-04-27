from __future__ import annotations

from pathlib import Path

from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer


def build_session_report(question: str, answer: str, sources: list[dict], output_path: str | Path) -> Path:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    styles = getSampleStyleSheet()
    story = [
        Paragraph("pdfTalk Pro Session Report", styles["Title"]),
        Spacer(1, 12),
        Paragraph(f"<b>Question:</b> {question}", styles["BodyText"]),
        Spacer(1, 8),
        Paragraph(f"<b>Answer:</b> {answer}", styles["BodyText"]),
        Spacer(1, 12),
        Paragraph("<b>Sources</b>", styles["Heading2"]),
    ]

    for source in sources:
        story.append(
            Paragraph(
                f"{source.get('source')} | page {source.get('page')}<br/>{source.get('excerpt', '')}",
                styles["BodyText"],
            )
        )
        story.append(Spacer(1, 8))

    SimpleDocTemplate(str(path), pagesize=LETTER).build(story)
    return path
