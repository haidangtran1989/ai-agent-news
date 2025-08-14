import time
import logging
import requests
import feedparser
from bs4 import BeautifulSoup
from datetime import datetime
from news_db import NewsDB
from email.utils import parsedate_to_datetime


class NewsCrawler:
    """Fetches AI agent news from multiple RSS sources."""

    def __init__(self, sources: list[str], db: NewsDB, interval: int = 5):
        """
        Args:
            sources (list): List of RSS feed URLs.
            db (NewsDB): Database handler instance.
            interval (int): Delay between crawling runs in seconds (default 1 hour).
        """
        self.sources = sources
        self.db = db
        self.interval = interval
        self.logger = logging.getLogger(self.__class__.__name__)

    def fetch_feed(self, url: str) -> list[dict]:
        """Parse RSS feed and return list of entries."""
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(url, headers=headers)
        feed = feedparser.parse(response.content)
        return feed.entries

    def clean_html(self, html: str) -> str:
        """Remove HTML tags from a string."""
        return BeautifulSoup(html, "html.parser").get_text()

    def parse_entry(self, entry) -> dict:
        """Extract fields from a feed entry and return a cleaned news dict."""
        title = entry.get("title", "").strip()
        summary = self.clean_html(entry.get("summary", "").strip())
        url = entry.get("link", "").strip()
        published_date_string = entry.get("published", "").strip()
        title_summary = (title + " " + summary).lower()
        if ("ai" not in title_summary) or ("agent" not in title_summary):
            return None

        # Parse to datetime format
        try:
            dt = parsedate_to_datetime(published_date_string)
            published_date = dt.isoformat()
        except Exception:
            published_date = datetime.utcnow().isoformat()

        return {
            "title": title,
            "summary": summary,
            "link": url,
            "published": published_date
        }

    def crawl(self):
        """Crawl all sources and store new articles."""
        for url in self.sources:
            self.logger.info(f"Crawling feed: {url}")
            try:
                entries = self.fetch_feed(url)
                for entry in entries:
                    news_item = self.parse_entry(entry)
                    if news_item is None:
                        continue
                    if not self.db.is_existing_url(news_item["link"]):
                        self.db.insert_news(news_item)
                        self.logger.info(f"Inserted: {news_item['title']}")
                    else:
                        self.logger.debug(f"Skipped duplicate: {news_item['link']}")
            except Exception as e:
                self.logger.error(f"Failed to fetch {url}: {e}")

    def run(self):
        """Continuously crawl feeds at defined intervals."""
        self.logger.info("News crawler started.")
        while True:
            self.crawl()
            self.logger.info(f"Sleeping for {self.interval} seconds...")
            time.sleep(self.interval)
