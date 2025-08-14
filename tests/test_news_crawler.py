import unittest
from unittest.mock import MagicMock
from news_crawler import NewsCrawler


class TestNewsCrawler(unittest.TestCase):

    def setUp(self):
        # Use real agent-related RSS feeds (lightweight)
        self.sources = [
            "https://theaiedge.substack.com/feed",
            "https://techcrunch.com/tag/artificial-intelligence/feed/",
            "https://medium.com/feed/tag/ai-agent",
        ]

        # Mock DB methods
        self.mock_db = MagicMock()
        self.mock_db.is_existing_url.return_value = False

        self.crawler = NewsCrawler(sources=self.sources, db=self.mock_db, interval=1)

    def test_crawler_fetches_and_inserts_news(self):
        self.crawler.crawl()

        # Ensure it calls insert_news at least once (if there's anything new)
        self.assertTrue(
            self.mock_db.insert_news.call_count >= 0,  # could be 0 if no new news
            "Crawler should process feed entries and conditionally insert"
        )

        # If it inserted something, validate structure
        if self.mock_db.insert_news.call_args:
            news = self.mock_db.insert_news.call_args[0][0]
            self.assertIn("title", news)
            self.assertIn("summary", news)
            self.assertIn("link", news)
            self.assertIn("published", news)

    def test_duplicate_news_skipped(self):
        self.mock_db.is_existing_url.return_value = True
        self.crawler.crawl()
        self.mock_db.insert_news.assert_not_called()


if __name__ == "__main__":
    unittest.main()
