
import feedparser

from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

from sqlalchemy import func, or_

from app.database import SessionLocal
from app.models.articles import Article
from app.services.source_health_service import record_source_health


RSS_FEEDS = {
    "The Hacker News": "https://feeds.feedburner.com/TheHackersNews",
    "TechCrunch": "https://techcrunch.com/feed/",
}


def fetch_tech_news():

    for source, rss_url in RSS_FEEDS.items():

        print(f"\nFetching from: {source}")

        db = SessionLocal()

        now = datetime.now(timezone.utc)
        last_24_hours = now - timedelta(hours=24)

        recent_count = 0
        inserted_count = 0
        latest_published_at = None

        try:
            feed = feedparser.parse(rss_url)

            print("Total articles found:", len(feed.entries))
            print("Parsing error:", bool(feed.get("bozo")))

            if feed.get("bozo"):
                raise ValueError(
                    f"RSS parsing failed: {feed.get('bozo_exception')}"
                )

            for entry in feed.entries:

                published = entry.get("published")

                if not published:
                    continue

                try:
                    published_date = parsedate_to_datetime(published)

                    if published_date.tzinfo is None:
                        published_date = published_date.replace(
                            tzinfo=timezone.utc
                        )

                    published_date = published_date.astimezone(
                        timezone.utc
                    )

                except (TypeError, ValueError, OverflowError):
                    print("Invalid publication date. Skipping entry.")
                    continue

                if (
                    latest_published_at is None
                    or published_date > latest_published_at
                ):
                    latest_published_at = published_date

                if published_date < last_24_hours or published_date > now:
                    continue

                title = entry.get("title", "").strip()
                url = entry.get("link", "").strip()

                if not title or not url:
                    continue

                recent_count += 1

                existing_article = db.query(Article).filter(
                    or_(
                        Article.url == url,
                        func.lower(Article.title) == title.lower()
                    )
                ).first()

                if existing_article:
                    print("Article already exists:", title)
                    continue

                article = Article(
                    title=title,
                    source=source,
                    category="tech_news",
                    url=url,
                    published_at=published_date,
                    original_description=entry.get("summary", ""),
                    summary=None,
                )

                db.add(article)
                inserted_count += 1

                print("New article added:", title)

            db.commit()

            record_source_health(
                source_name=source,
                category="tech_news",
                source_url=rss_url,
                fetch_status="success",
                total_fetched=len(feed.entries),
                recent_articles=recent_count,
                inserted_articles=inserted_count,
                latest_published_at=latest_published_at,
            )

            print("\nSOURCE REPORT:", source)
            print("Articles fetched:", len(feed.entries))
            print("Articles within 24 hours:", recent_count)
            print("New articles inserted:", inserted_count)

        except Exception as error:

            db.rollback()

            print("Source collection failed:", source)
            print("Error:", error)

            record_source_health(
                source_name=source,
                category="tech_news",
                source_url=rss_url,
                fetch_status="failed",
                total_fetched=0,
                recent_articles=recent_count,
                inserted_articles=0,
                error_message=str(error),
            )

        finally:
            db.close()


if __name__ == "__main__":
    fetch_tech_news()
