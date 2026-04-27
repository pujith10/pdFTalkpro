from core.compare import compare_sources, is_compare_query


def test_detect_compare_keywords():
    assert is_compare_query("Compare the ARM and 8051 datasheets")
    assert not is_compare_query("Summarize chapter 3")


def test_group_sources():
    grouped = compare_sources(
        [
            {"source": "a.pdf", "page": 1},
            {"source": "a.pdf", "page": 2},
            {"source": "b.pdf", "page": 5},
        ]
    )
    assert len(grouped["a.pdf"]) == 2
    assert len(grouped["b.pdf"]) == 1
