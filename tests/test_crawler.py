import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from bs4 import BeautifulSoup
from crawler import AsyncWebCrawler
from database import CrawlerDatabase


def test_is_valid_internal_url():
    crawler = AsyncWebCrawler(base_domain="docs.python.org")
    assert crawler.is_valid_internal_url("https://docs.python.org/3/tutorial/") is True
    assert crawler.is_valid_internal_url("https://example.com/page") is False


def test_update_search_index_filters_short_words_and_duplicates():
    crawler = AsyncWebCrawler()
    html = "<html><body><p>Python python is fun and asyncio works!</p></body></html>"
    soup = BeautifulSoup(html, "html.parser")
    url = "https://docs.python.org/3/"

    crawler.update_search_index(url, soup)

    assert "python" in crawler.search_index
    assert crawler.search_index["python"] == [url]  # no duplicate URL
    assert "asyncio" in crawler.search_index
    assert "is" not in crawler.search_index  # length <= 3 filtered out
    assert "fun" not in crawler.search_index


def test_sqlite_save_and_intersecting_search():
    db = CrawlerDatabase(":memory:")
    sample_index = {
        "python": ["https://a.com", "https://b.com"],
        "asyncio": ["https://b.com", "https://c.com"],
    }
    db.save_search_index(sample_index)

    assert db.search(["python", "asyncio"]) == {"https://b.com"}
    assert db.search(["python"]) == {"https://a.com", "https://b.com"}
    assert db.search(["nonexistent"]) == set()
    db.close()