from app.tools.search import search_web


def test_web_search():
    results = search_web("What is generative AI?", max_results=3)

    assert isinstance(results, list)
    assert len(results) > 0

    for result in results:
        assert result.get("title")
        assert result.get("url")
        assert result.get("content")