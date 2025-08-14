import unittest
import os
from datetime import datetime
from news_db import NewsDB

TEST_DB_PATH = "test_news.db"


class TestNewsDB(unittest.TestCase):

    def setUp(self):
        self.db = NewsDB(db_path=TEST_DB_PATH)

    def tearDown(self):
        if os.path.exists(TEST_DB_PATH):
            os.remove(TEST_DB_PATH)

    def test_insert_and_retrieve_news(self):
        news_item = {
            'title': "Test News",
            'link': "http://example.com/test-news",
            'published': datetime.utcnow().isoformat(),
            'summary': "Test summary"
        }

        self.db.insert_news(news_item)
        result = self.db.get_news_last_week()

        self.assertGreaterEqual(len(result), 1)
        self.assertTrue(any(item['link'] == news_item['link'] for item in result))

    def test_ignore_duplicate_link(self):
        news_item = {
            'title': "Duplicate Test",
            'link': "http://example.com/dup",
            'published': datetime.utcnow().isoformat(),
            'summary': "Once"
        }

        self.db.insert_news(news_item)
        self.db.insert_news(news_item)
        result = self.db.get_news_last_week()
        count = len([item for item in result if item['link'] == news_item['link']])

        self.assertEqual(count, 1)

