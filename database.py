import sqlite3
from datetime import datetime, timezone


class CrawlerDatabase:
    def __init__(self, db_path="crawler.db"):
        self.db_path = db_path
        self.conn = sqlite3.connect(self.db_path)
        self.create_tables()

    def create_tables(self):
        cur = self.conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS pages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT UNIQUE NOT NULL,
                crawled_at TEXT NOT NULL
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS inverted_index (
                keyword TEXT NOT NULL,
                page_id INTEGER NOT NULL,
                FOREIGN KEY (page_id) REFERENCES pages(id),
                UNIQUE (keyword, page_id)
            )
        """)
        self.conn.commit()

    def save_search_index(self, search_index: dict[str, list[str]]):
        cur = self.conn.cursor()
        now = datetime.now(timezone.utc).isoformat()

        for keyword, urls in search_index.items():
            for url in urls:
                cur.execute(
                    "INSERT OR IGNORE INTO pages (url, crawled_at) VALUES (?, ?)",
                    (url, now),
                )
                cur.execute("SELECT id FROM pages WHERE url = ?", (url,))
                page_id = cur.fetchone()[0]
                cur.execute(
                    "INSERT OR IGNORE INTO inverted_index (keyword, page_id) VALUES (?, ?)",
                    (keyword, page_id),
                )
        self.conn.commit()

    def search(self, terms: list[str]) -> set[str]:
        cleaned_terms = ["".join(c for c in t.lower() if c.isalnum()) for t in terms if t.strip()]
        if not cleaned_terms:
            return set()

        cur = self.conn.cursor()
        placeholders = ",".join("?" for _ in cleaned_terms)
        query = f"""
            SELECT p.url
            FROM pages p
            JOIN inverted_index i ON p.id = i.page_id
            WHERE i.keyword IN ({placeholders})
            GROUP BY p.id
            HAVING COUNT(DISTINCT i.keyword) = ?
        """
        cur.execute(query, (*cleaned_terms, len(set(cleaned_terms))))
        return {row[0] for row in cur.fetchall()}

    def close(self):
        self.conn.close()