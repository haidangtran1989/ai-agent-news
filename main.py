import logging
import threading
from news_db import NewsDB
from news_crawler import NewsCrawler
from news_ranker import NewsRanker
from news_scheduler import NewsScheduler


def setup_logger():
    """Configure application-wide logging."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )


def main():
    """Main entry point for the news pipeline."""
    setup_logger()

    # Define news sources to crawl
    rss_sources = [
        "https://theaiedge.substack.com/feed",
        "https://techcrunch.com/tag/artificial-intelligence/feed/",
        "https://medium.com/feed/tag/ai-agent",
    ]

    # Initialize core components
    db = NewsDB()
    crawler = NewsCrawler(sources=rss_sources, db=db)
    ranker = NewsRanker()
    scheduler = NewsScheduler(ranker, db)

    # Run the crawler in a background thread
    threading.Thread(target=crawler.run, daemon=True).start()

    # Start the weekly email scheduler (blocking call)
    scheduler.start()

    # Keep the main thread alive (manual exit with Ctrl+C)
    try:
        while True:
            pass
    except KeyboardInterrupt:
        logging.info("Shutting down gracefully...")


if __name__ == "__main__":
    main()
