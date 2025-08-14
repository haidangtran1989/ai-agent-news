import unittest
from news_ranker import NewsRanker


class TestNewsRanker(unittest.TestCase):

    def setUp(self):
        self.ranker = NewsRanker()

    def test_score_news_item_sum(self):
        news_item = {
            "title": "AI Agent breakthrough in robotics",
            "summary": "The AI agent improves robotic control and AI safety."
        }
        score = self.ranker._score_news_item(news_item)
        expected_score = 11
        self.assertEqual(score, expected_score)

    def test_deduplicate_news(self):
        news_list = [
            {"title": "AI Agent Launch", "summary": "First summary"},
            {"title": "ai agent launch", "summary": "Duplicate with different case"},
            {"title": "New AI Agent Discovered", "summary": "Another news"},
            {"title": "New AI Agent Discovered!", "summary": "Duplicate with punctuation"},
        ]
        deduped = self.ranker._deduplicate_news(news_list)
        self.assertEqual(len(deduped), 2)
        titles = [n["title"] for n in deduped]
        self.assertIn("AI Agent Launch", titles)
        self.assertIn("New AI Agent Discovered", titles)

    def test_rank_news(self):
        news_list = [
            {"title": "AI Agent Launch", "summary": "Launch summary"},
            {"title": "AI Agent Launch", "summary": "Duplicate summary"},
            {"title": "AI breakthrough", "summary": "Breakthrough summary"},
        ]
        top_news = self.ranker.rank_news(news_list, top_k=10)
        self.assertEqual(len(top_news), 2)  # deduplicated
        titles = [n["title"] for n in top_news]
        self.assertIn("AI Agent Launch", titles)
        self.assertIn("AI breakthrough", titles)


if __name__ == "__main__":
    unittest.main()
