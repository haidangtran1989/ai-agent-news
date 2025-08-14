import logging
import smtplib
import ssl
import schedule
import time
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from threading import Thread
from datetime import datetime
import os
from dotenv import load_dotenv


logger = logging.getLogger(__name__)
load_dotenv()


class NewsScheduler:
    """
    A class to schedule and send ranked news summaries via email.
    """

    def __init__(self, ranker, db, send_time=os.getenv("SEND_TIME"), send_day=os.getenv("SEND_DAY")):
        self.ranker = ranker
        self.db = db
        self.send_time = send_time
        self.send_day = send_day.lower()

        self.smtp_port = int(os.getenv("SMTP_PORT", 465))
        self.smtp_user = os.getenv("SMTP_USER")
        self.smtp_password = os.getenv("SMTP_PASSWORD")
        self.from_email = os.getenv("FROM_EMAIL")
        self.to_email = os.getenv("TO_EMAIL")

    def compose_email(self, ranked_news):
        """
        Compose the email message from ranked news items.
        """
        message = MIMEMultipart("alternative")
        message["Subject"] = "Weekly AI Agent News Digest"
        message["From"] = self.from_email
        message["To"] = self.to_email

        html = "<h2>Top AI Agent News This Week</h2><ul>"
        for item in ranked_news[:10]:
            summary = item['summary']
            summary_words = summary.split()
            max_words = 50
            summary = " ".join(summary_words[:max_words])
            if len(summary_words) > max_words:
                summary += " ..."
            html += f"<li><a href='{item['link']}'>{item['title']}</a><br><small>{summary}</small></li><br>"
        html += "</ul>"

        message.attach(MIMEText(html, "html"))
        return message

    def send_email(self):
        """
        Send the email via SMTP.
        """
        news = self.db.get_news_last_week()
        if not news:
            logger.warning("No news found in the last week")
            return

        ranked_news = self.ranker.rank_news(news)
        email_message = self.compose_email(ranked_news)

        """
        Send an email using SMTP_SSL with the given credentials.
        """
        context = ssl.create_default_context()
        with smtplib.SMTP_SSL("smtp.gmail.com", self.smtp_port, context=context) as smtp_connection:
            smtp_connection.login(self.smtp_user, self.smtp_password)
            smtp_connection.send_message(email_message)
        return email_message

    def job(self):
        """
        Retrieve, rank, and email the weekly news digest.
        """
        logger.info("Running scheduled news job at %s", datetime.utcnow())
        self.send_email()

    def start(self):
        """
        Start the background scheduler.
        """
        logger.info("Starting scheduler: Every %s at %s", self.send_day.capitalize(), self.send_time)
        getattr(schedule.every(), self.send_day).at(self.send_time).do(self.job)

        def run_scheduler():
            while True:
                schedule.run_pending()
                time.sleep(60)

        Thread(target=run_scheduler, daemon=True).start()
