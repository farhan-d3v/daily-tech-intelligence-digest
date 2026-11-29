import re
from datetime import datetime, timedelta, timezone

from app.database import SessionLocal
from app.models.articles import Article
from app.models.watchlist import Watchlist, Alert


def generate_alerts():

    db = SessionLocal()

    created_count = 0

    try:
        cutoff_time = datetime.now(timezone.utc) - timedelta(hours=24)

        watchlist_items = db.query(Watchlist).all()

        recent_articles = db.query(Article).filter(
            Article.published_at >= cutoff_time
        ).all()

        print(f"Technologies being monitored: {len(watchlist_items)}")
        print(f"Recent articles checked: {len(recent_articles)}")

        for item in watchlist_items:

            pattern = re.compile(
                r"(?<![A-Za-z0-9])"
                + re.escape(item.technology)
                + r"(?![A-Za-z0-9])",
                re.IGNORECASE
            )

            for article in recent_articles:

                searchable_text = " ".join([
                    article.title or "",
                    article.summary or "",
                    article.original_description or "",
                    article.affected_product or "",
                ])

                if not pattern.search(searchable_text):
                    continue

                existing_alert = db.query(Alert).filter(
                    Alert.watchlist_id == item.id,
                    Alert.article_id == article.id
                ).first()

                if existing_alert:
                    continue

                alert = Alert(
                    watchlist_id=item.id,
                    article_id=article.id
                )

                db.add(alert)
                created_count += 1

        db.commit()

        print(f"New alerts created: {created_count}")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    generate_alerts()