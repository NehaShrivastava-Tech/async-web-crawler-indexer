# crawler.py
import asyncio
import json
from collections import deque
from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup

from database import CrawlerDatabase


class NetworkResourceManager:
    def __init__(self, worker_name):
        self.worker_name = worker_name
        self.client = None

    async def __aenter__(self):
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        self.client = httpx.AsyncClient(timeout=10.0, headers=headers, follow_redirects=True)
        return self.client

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.client.aclose()


class AsyncWebCrawler:
    def __init__(self, base_domain="docs.python.org"):
        self.search_index = {}
        self.visited_urls = set()
        self.base_domain = base_domain

    def is_valid_internal_url(self, url: str) -> bool:
        return urlparse(url).netloc == self.base_domain

    async def start_crawl(self, seed_url, max_pages=10):
        """Automatically discovers and crawls links dynamically using BFS logic."""
        queue = deque([seed_url])
        pages_crawled = 0

        async with NetworkResourceManager("WorkerNode-Main") as client:
            while queue and pages_crawled < max_pages:
                current_url = queue.popleft()

                if current_url in self.visited_urls:
                    continue

                print(f"[{pages_crawled + 1}/{max_pages}] Crawling: {current_url}")
                try:
                    response = await client.get(current_url)
                    if response.status_code == 200:
                        self.visited_urls.add(current_url)
                        pages_crawled += 1

                        soup = BeautifulSoup(response.text, "html.parser")
                        self.update_search_index(current_url, soup)

                        for link in soup.find_all("a"):
                            href = link.get("href")
                            if href:
                                absolute_url = urljoin(current_url, href)
                                if self.is_valid_internal_url(absolute_url):
                                    if absolute_url not in self.visited_urls and absolute_url not in queue:
                                        queue.append(absolute_url)

                        await asyncio.sleep(0.5)
                except Exception as e:
                    print(f"Failed processing {current_url}: {e}")

    def update_search_index(self, url, soup):
        text = soup.get_text()
        words = text.lower().split()

        for word in words:
            cleaned_word = "".join(e for e in word if e.isalnum())
            if len(cleaned_word) > 3:
                if cleaned_word not in self.search_index:
                    self.search_index[cleaned_word] = []
                if url not in self.search_index[cleaned_word]:
                    self.search_index[cleaned_word].append(url)

    def save_index_to_disk(self, filename="index.json"):
        with open(filename, "w") as f:
            json.dump(self.search_index, f, indent=4)
        print(f"JSON index saved to '{filename}'!")


async def main():
    crawler = AsyncWebCrawler(base_domain="docs.python.org")
    seed = "https://docs.python.org/3/tutorial/index.html"

    print("--- Running Asynchronous Discovery Crawler ---")
    await crawler.start_crawl(seed, max_pages=8)
    crawler.save_index_to_disk()

    db = CrawlerDatabase("crawler.db")
    db.save_search_index(crawler.search_index)
    print("SQLite database saved to 'crawler.db'!")

    print("\n==================================================")
    print("RELATIONAL INTERSECTING SEARCH ENGINE READY")
    print("==================================================")

    while True:
        user_input = input("\nEnter search keywords (or type 'exit'): ").lower().strip()
        if user_input == "exit":
            break

        search_words = [w.strip() for w in user_input.split() if w.strip()]
        if not search_words:
            continue

        final_results = db.search(search_words)

        if final_results:
            print(f"Found {len(final_results)} page(s) for '{user_input}':")
            for idx, match in enumerate(sorted(final_results), 1):
                print(f"  {idx}. {match}")
        else:
            print("No matching documents found for those terms.")

    db.close()


if __name__ == "__main__":
    asyncio.run(main())