# 🧠 Agentic AI News Aggregator

A Python-based aggregator that scrapes and filters Agentic AI news from multiple sources to identify relevant updates about **agentic AI**, such as autonomous agents, AutoGPT, and LLM-based tools.

---

## 📌 Features

- 🔍 Scrapes Agentic AI news from:
  - [TechCrunch](https://techcrunch.com/)
  - [Medium](https://medium.com/)
  - [Substack](https://theaiedge.substack.com/)
- 📥  Saves news to a local SQLite database
- 🧠 Filters and ranks articles using keyword-based scoring
- ⏱  Supports weekly scheduling
- 🧪 Includes unit tests for each module

---

## 🗂️ Project Structure

```plaintext
agentic-ai-news/
├── main.py                  # Entry point
├── news_crawler.py          # News crawling logic via RSS
├── news_db.py               # SQLite interactions
├── news_ranker.py           # News ranking logic
├── news_scheduler.py        # Weekly scheduler
├── requirements.txt
├── README.md
└── tests/
    ├── test_news_crawler.py
    ├── test_news_db.py
    ├── test_news_ranker.py
    └── test_news_scheduler.py
```

---

## ⚙️ Setup Guide

### 🐍 1. Set Up a Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 📦 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 🔧 3. Configuration

In the .env you can see the format such as:

```bash
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=
FROM_EMAIL=your-email@gmail.com
TO_EMAIL=subscribers@example.com
SEND_DAY=saturday
SEND_TIME=14:00
```

Please set up the SMTP in Gmail, to get the SMTP_PASSWORD. You can customize the SEND_DAY and SEND_TIME to what you prefer.

### 🧪 4. Running Tests
We use pytest for unit testing.

1. Install pytest

```bash
pip install pytest
```

3. Run All Tests

```bash
pytest tests/
```

### 🚀 5. Run the tool

```bash
python main.py
```

This will:
- Load news from Agentic AI-related RSS feeds
- Rank Agentic AI–related articles, to find the most important
- Store results in a local SQLite database (news.db)
