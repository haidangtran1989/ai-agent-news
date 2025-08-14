import re
import string
from collections import Counter
from typing import List, Dict
import logging
import nltk
from nltk.corpus import stopwords

# You can install python-Levenshtein or use difflib for fuzzy matching if desired.
# Here, we do simple exact normalized matching for deduplication.


class NewsRanker:
    """
    Class to rank news items based on term frequency of non-stop words in title and summary.
    Also deduplicates similar news based on normalized titles.
    """

    def __init__(self):
        nltk.download("stopwords", quiet=True)
        self.stop_words = set(stopwords.words("english"))
        self.logger = logging.getLogger(self.__class__.__name__)

    def _normalize_text(self, text: str) -> str:
        """
        Lowercase, remove punctuation, strip whitespace.
        """
        text = text.lower()
        text = text.translate(str.maketrans("", "", string.punctuation))
        return text.strip()

    def _tokenize(self, text: str) -> List[str]:
        """
        Tokenize text into words, filter stop words.
        """
        tokens = re.findall(r"\b\w+\b", text.lower())
        filtered = [t for t in tokens if t not in self.stop_words]
        return filtered

    def _score_news_item(self, news_item: Dict) -> int:
        """
        Calculate score for a single news item as the sum of term frequencies
        from title and summary.
        """
        title_tokens = self._tokenize(news_item.get("title", ""))
        summary_tokens = self._tokenize(news_item.get("summary", ""))

        all_tokens = title_tokens + summary_tokens
        freq_counter = Counter(all_tokens)
        score = sum(freq_counter.values())

        self.logger.debug(f"Scoring news '{news_item.get('title')}', score: {score}")
        return score

    def _deduplicate_news(self, ranked_news: List[Dict]) -> List[Dict]:
        """
        Deduplicate news items by normalized title.
        Keeps the first occurrence, removes duplicates.
        """
        seen_titles = set()
        deduped_news = []
        for news in ranked_news:
            norm_title = self._normalize_text(news.get("title", ""))
            if norm_title not in seen_titles:
                seen_titles.add(norm_title)
                deduped_news.append(news)
            else:
                self.logger.debug(f"Duplicate news removed: {news.get('title')}")
        return deduped_news

    def rank_news(self, news_list: List[Dict], top_k: int = 10) -> List[Dict]:
        """
        Rank the list of news items by summed term frequency score,
        then deduplicate and return top_k.
        """
        self.logger.info("Ranking news items")
        scored_news = []
        for news in news_list:
            score = self._score_news_item(news)
            scored_news.append((score, news))

        # Sort by descending score
        scored_news.sort(key=lambda x: x[0], reverse=True)

        # Extract sorted news only
        sorted_news = [item[1] for item in scored_news]

        # Deduplicate
        deduped_news = self._deduplicate_news(sorted_news)

        # Return top_k
        top_news = deduped_news[:top_k]

        self.logger.info(f"Selected top {len(top_news)} news items after deduplication")
        return top_news
