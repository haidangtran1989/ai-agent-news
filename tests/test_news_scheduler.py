import unittest
from news_scheduler import NewsScheduler
from news_ranker import NewsRanker
from unittest.mock import MagicMock


class TestNewsScheduler(unittest.TestCase):

    def setUp(self):
        self.ranker = NewsRanker()
        self.mock_db = MagicMock()
        self.mock_db.get_news_last_week.return_value = [
            {
                "title": "AI Agent beats humans",
                "summary": "Outperforms devs",
                "link": "https://example.com/ai-agent-beats",
                "published": "2025-07-21"
            },
            {
                "title": "Agent for Research",
                "summary": "Summarizes papers",
                "link": "https://example.com/agent-research",
                "published": "2025-07-20"
            }
        ]
        self.scheduler = NewsScheduler(
            ranker=self.ranker,
            db=self.mock_db,
        )

    def test_send_news(self):
        email_content = self.scheduler.send_email()
        self.assertTrue("AI Agent beats humans" in str(email_content))
        self.assertTrue("Agent for Research" in str(email_content))


if __name__ == "__main__":
    unittest.main()
