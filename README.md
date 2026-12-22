# 🕷️ Asynchronous Web Crawler & Inverted Search Indexer

A high-performance, concurrent web discovery and text indexing engine built from scratch in Python. This project demonstrates asynchronous I/O architectures (`asyncio`, `httpx`), Breadth-First Search (BFS) link discovery, SQLite relational persistence, inverted-index search, and unit testing with `pytest`.

---

## 🚀 Architectural Overview

1. **Asynchronous Page Fetching Pipeline (`crawler.py`):** Uses `asyncio` and `httpx.AsyncClient` to issue non-blocking I/O requests concurrently with rate limiting and fault tolerance.
2. **Inverted Search Index & Persistence (`database.py` + `index.json`):** Cleans, tokenizes, and maps keywords to source URLs inside a normalized **SQLite** database (`pages`, `inverted_index`) alongside a JSON export (`index.json`) for fast `O(1)` key lookups and multi-term intersecting queries.

---

## 🛠️ Core Engineering Features

* **Concurrent Network I/O:** Built with Python's `asyncio` event loop and `httpx.AsyncClient` to avoid blocking threads during network calls.
* **Dynamic BFS Link Discovery:** Parses HTML anchor (`<a>`) tags using `BeautifulSoup`, validates domain boundaries, and enqueues discovered links for Breadth-First Search traversal.
* **Custom Async Resource Lifecycle:** Implements `__aenter__` and `__aexit__` to manage connection pool creation and deterministic cleanup.
* **Intersecting Multi-Term Search:** Supports multi-keyword queries (e.g., `"tutorial functions"`) to return only pages matching *all* terms via set intersection / SQL relational queries.
* **Dual Persistence Layer:** Stores normalized crawl records and inverted index mappings in **SQLite** (`crawler.db`) with JSON export (`index.json`).
* **Automated Unit Testing:** Includes a `pytest` test suite covering URL filtering, tokenization, and database query accuracy.

---

## 📁 Repository File Layout

```text
📦 async-web-crawler-indexer
 ┣ 📂 tests
 ┃ ┗ 📜 test_crawler.py   # pytest unit tests
 ┣ 📜 crawler.py          # Asynchronous BFS crawler & interactive search CLI
 ┣ 📜 database.py         # SQLite normalized schema & query layer
 ┣ 📜 index.json          # Exported inverted index JSON snapshot
 ┣ 📜 requirements.txt    # Project dependencies
 ┗ 📜 README.md
```

---

## 🏃 Getting Started

### Prerequisites
* Python 3.8+

### 1. Clone the Repository
```bash
git clone https://github.com/NehaShrivastava-Tech/async-web-crawler-indexer.git
cd async-web-crawler-indexer
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the Crawler & Search Engine
```bash
python crawler.py
```

### 4. Run Unit Tests
```bash
pytest
```

---

## 🎯 Sample Run

```text
--- Running Production Asynchronous Discovery Crawler ---
🕷️ [1/8] Crawling: https://docs.python.org/3/tutorial/index.html
🕷️ [2/8] Crawling: https://docs.python.org/3/tutorial/appended.html
💾 Database saved successfully to 'index.json'!

==================================================
🔍 RELATIONAL INTERSECTING SEARCH ENGINE READY
==================================================

Enter search keywords (or type 'exit'): tutorial functions
🎯 Found 2 page(s) for 'tutorial functions':
  1. https://docs.python.org/3/tutorial/index.html
  2. https://docs.python.org/3/library/functions.html
```

**Sample `index.json` snippet:**
```json
{
  "tutorial": [
    "https://docs.python.org/3/tutorial/index.html",
    "https://docs.python.org/3/tutorial/introduction.html"
  ],
  "asynchronous": [
    "https://docs.python.org/3/library/asyncio.html"
  ]
}
```

---

## 💡 System Design Key Takeaways

* **Network Fault Tolerance:** Wraps I/O pools in `try/except` blocks to gracefully handle failed requests or HTTP 404/500 responses without crashing the event loop.
* **Polite Crawling Rate Limits:** Uses `asyncio.sleep` between fetches to avoid overwhelming target servers.
* **Time–Space Tradeoff:** Pre-computes an inverted index to replace full-document linear scans with fast key lookups.
*
