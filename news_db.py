import sqlite3
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class NewsDB:
    """
    A class to manage storing and querying news in an SQLite database.
    """

    def __init__(self, db_path="news.db"):
        self.db_path = db_path
        self._init_db()

    def _connect(self):
        return sqlite3.connect(self.db_path)

    def _init_db(self):
        """
        Initialize the news table.
        """
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS news (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT,
                    link TEXT UNIQUE,
                    published DATETIME,
                    summary TEXT
                )
            ''')
            conn.commit()
            logger.info("Database initialized")

    def is_existing_url(self, url: str) -> bool:
        """
        Check if a news item with the given URL already exists in the database.

        Args:
            url (str): The URL of the news article.

        Returns:
            bool: True if the URL exists, False otherwise.
        """
        cursor = self._connect().cursor()
        cursor.execute("SELECT 1 FROM news WHERE link = ? LIMIT 1", (url,))
        return cursor.fetchone() is not None

    def insert_news(self, news_item):
        """
        Insert a single news item if its link is not already in the database.
        """
        try:
            with self._connect() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT OR IGNORE INTO news (title, link, published, summary)
                    VALUES (?, ?, ?, ?)
                ''', (news_item['title'], news_item['link'], news_item['published'], news_item['summary']))
                conn.commit()
                logger.info("Inserted news: %s, published at %s", news_item['title'], news_item['published'])
        except Exception as e:
            logger.error("Failed to insert news item", exc_info=True)

    def get_news_last_week(self):
        """
        Retrieve news items published in the last 7 days.
        """
        one_week_ago = datetime.utcnow() - timedelta(days=7)
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT title, link, published, summary
                FROM news
                WHERE published >= ?
                ORDER BY published DESC
            ''', (one_week_ago,))
            rows = cursor.fetchall()
            return [
                {
                    'title': row[0],
                    'link': row[1],
                    'published': datetime.fromisoformat(row[2]),
                    'summary': row[3]
                }
                for row in rows
            ]
