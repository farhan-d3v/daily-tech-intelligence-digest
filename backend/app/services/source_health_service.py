
from datetime import datetime, timezone

from app.database import SessionLocal
from app.models.source_health import SourceHealth


def record_source_health(
    source_name,
    category,
    source_url,
    fetch_status,
    total_fetched=0,
    recent_articles=0,
    inserted_articles=0,
    latest_published_at=None,
    error_message=None,
):
    db = SessionLocal()

    try:
        now = datetime.now(timezone.utc)

        source = db.query(SourceHealth).filter(
            SourceHealth.source_name == source_name
        ).first()

        if source is None:
            source = SourceHealth(
                source_name=source_name,
                category=category,
                source_url=source_url,
                last_checked_at=now,
                fetch_status=fetch_status,
            )
            db.add(source)

        source.category = category
        source.source_url = source_url
        source.last_checked_at = now
        source.fetch_status = fetch_status
        source.total_fetched = total_fetched
        source.recent_articles = recent_articles
        source.inserted_articles = inserted_articles
        source.error_message = error_message

        if fetch_status == "success":
            source.last_successful_fetch_at = now

        if latest_published_at is not None:
            source.latest_published_at = latest_published_at

        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()
