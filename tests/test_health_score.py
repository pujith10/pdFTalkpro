from core.health_score import compute_health_score
from core.models import ExtractedPage


def test_health_score_flags_sparse_docs():
    pages = [
        ExtractedPage(page=1, text="short", source="a.pdf"),
        ExtractedPage(page=2, text="", source="a.pdf"),
    ]
    result = compute_health_score(pages)
    assert result["score"] <= 0.5
    assert result["warnings"]
