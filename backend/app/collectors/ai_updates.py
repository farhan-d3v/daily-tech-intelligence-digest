
import feedparser

from datetime import datetime, timedelta, timezone
from sqlalchemy import func, or_

from app.database import SessionLocal
from app.models.articles import Article
from app.services.source_health_service import record_source_health


RSS_FEEDS = {
    "OpenAI": "https://openai.com/news/rss.xml",
    "Google DeepMind": "https://deepmind.google/blog/rss.xml",
    "Google AI Blog": "https://blog.google/technology/ai/rss/",
}


def get_published_date(entry):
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
        latest_published_at = None

        print("\n======================================")
        print("Fetching from:", source)
        print("Feed URL:", rss_url)

        db = SessionLocal()

        try:
            feed = feedparser.parse(rss_url)

            print("HTTP Status:", feed.get("status"))
            print("Feed parsing error:", bool(feed.get("bozo")))
            print("Total articles fetched:", len(feed.entries))

            if feed.get("bozo"):
                raise ValueError(
                    f"RSS parsing failed: {feed.get('bozo_exception')}"
                )

            for entry in feed.entries:

                published_date = get_published_date(entry)

                if not published_date:
                    missing_date_count += 1
                    continue

                if (
                    latest_published_at is None
                    or published_date > latest_published_at
                ):
                    latest_published_at = published_date

                if published_date < last24_hr or published_date > now:
                    continue

                recent_count += 1

                title = entry.get("title", "").strip()
                url = entry.get("link", "").strip()

                if not title or not url:
                    print("Skipping entry with missing title or URL")
                    continue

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
                inserted_count += 1

                print("Inserted:", title)

            db.commit()

            record_source_health(
                source_name=source,
                category="ai_updates",
                source_url=rss_url,
                fetch_status="success",
                total_fetched=len(feed.entries),
                recent_articles=recent_count,
                inserted_articles=inserted_count,
                latest_published_at=latest_published_at,
            )

        except Exception as error:

            db.rollback()

            print("Error processing source:", source)
            print("Error:", error)

            record_source_health(
                source_name=source,
                category="ai_updates",
                source_url=rss_url,
                fetch_status="failed",
                total_fetched=0,
                recent_articles=recent_count,
                inserted_articles=0,
                error_message=str(error),
            )

        finally:
            db.close()

        print("\nSOURCE REPORT:", source)
        print("Total fetched:", len(feed.entries) if 'feed' in locals() else 0)
        print("Within last 24 hours:", recent_count)
        print("Missing dates:", missing_date_count)
        print("Duplicates:", duplicate_count)
        print("New articles inserted:", inserted_count)
        print("======================================")


if __name__ == "__main__":
    fetch_ai_updates()
