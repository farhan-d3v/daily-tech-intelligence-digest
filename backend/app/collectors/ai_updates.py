
import feedparser

from datetime import datetime, timedelta, timezone

from sqlalchemy import func, or_

from app.database import SessionLocal
from app.models.articles import Article


RSS_FEEDS = {
    "OpenAI": "https://openai.com/news/rss.xml",
    "Google DeepMind": "https://deepmind.google/blog/rss.xml",
    "Google AI Blog": "https://blog.google/technology/ai/rss/",
}


def get_published_date(entry):
    """
    Get the article date.

    Prefer published_parsed.
    Use updated_parsed if publication date is unavailable.
    Convert the result to timezone-aware UTC.
    """

    parsed_date = (
        entry.get("published_parsed")
        or entry.get("updated_parsed")
    )

    if not parsed_date:
        return None

    return datetime(*parsed_date[:6], tzinfo=timezone.utc)


def fetch_ai_updates():

    now = datetime.now(timezone.utc)
    last24_hr = now - timedelta(hours=24)

    print("Current UTC time:", now)
    print("24-hour cutoff:", last24_hr)

    for source, rss_url in RSS_FEEDS.items():

        recent_count = 0
        inserted_count = 0
        missing_date_count = 0
        duplicate_count = 0

        print("\n======================================")
        print("Fetching from:", source)
        print("Feed URL:", rss_url)

        feed = feedparser.parse(rss_url)

        print("HTTP Status:", feed.get("status"))
        print("Feed parsing error:", feed.get("bozo", 0))
        print("Total articles fetched:", len(feed.entries))
        print("\nNewest 5 articles:")

        for entry in feed.entries[:5]:
            print("Title:", entry.get("title"))
            print("Published:", entry.get("published"))
            print("Updated:", entry.get("updated"))
            print("--------------------")

        if feed.get("bozo"):
            print("Parsing details:", feed.get("bozo_exception"))

        db = SessionLocal()

        try:

            for entry in feed.entries:

                published_date = get_published_date(entry)

                # Track entries without usable dates.
                if not published_date:
                    missing_date_count += 1
                    continue

                # Keep only articles from the last 24 hours.
                if published_date < last24_hr or published_date > now:
                    continue

                recent_count += 1

                title = entry.get("title", "").strip()
                url = entry.get("link", "").strip()

                if not title or not url:
                    print("Skipping entry with missing title or URL")
                    continue

                # Check for existing URL or title.
                existing_article = db.query(Article).filter(
                    or_(
                        Article.url == url,
                        func.lower(Article.title) == title.lower()
                    )
                ).first()

                if existing_article:
                    duplicate_count += 1
                    continue

                original_description = (
                    entry.get("summary")
                    or entry.get("description")
                    or ""
                )

                article = Article(
                    title=title,
                    source=source,
                    category="ai_updates",
                    url=url,
                    published_at=published_date,
                    original_description=original_description,
                    summary=None
                )

                db.add(article)
                db.commit()

                inserted_count += 1

                print("Inserted:", title)

        except Exception as e:

            db.rollback()

            print("Error processing source:", source)
            print("Error:", e)

            raise

        finally:
            db.close()

        # Report statistics separately for each source.
        print("\nSOURCE REPORT:", source)
        print("Total fetched:", len(feed.entries))
        print("Within last 24 hours:", recent_count)
        print("Missing dates:", missing_date_count)
        print("Duplicates:", duplicate_count)
        print("New articles inserted:", inserted_count)
        print("======================================")


if __name__ == "__main__":
    fetch_ai_updates()
