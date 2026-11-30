
import time
from google.genai import errors

from app.database import SessionLocal
from app.models.articles import Article
from app.models.watchlist import Alert
from app.services.gemini_service import analyze_article


BATCH_SIZE = 5
REQUEST_DELAY_SECONDS = 2

CATEGORIES = ["tech_news", "ai_updates", "vulnerability"]


def analyze_with_retry(title, description, category):
    for attempt in range(1, 4):
        try:
            return analyze_article(
                title=title,
                description=description,
                category=category
            )

        except errors.APIError as e:
            status_code = e.code

            if status_code not in [429, 500, 502, 503, 504]:
                raise

            print(f"Temporary Gemini API error: {status_code}")

            if attempt < 3:
                wait_time = 2 ** attempt
                print(f"Retrying in {wait_time} seconds...")
                time.sleep(wait_time)
            else:
                raise


def process_articles():
    successful = 0
    failed = 0
    skipped = 0

    db = SessionLocal()

    try:
        alert_article_ids = (
            db.query(Alert.article_id)
            .filter(Alert.is_read.is_(False))
            .distinct()
        )

        alert_articles = (
            db.query(Article)
            .filter(
                Article.id.in_(alert_article_ids),
                Article.llm_processed.is_(False),
                Article.category.in_(CATEGORIES),
                Article.original_description.isnot(None),
                Article.original_description != ""
            )
            .order_by(Article.published_at.desc())
            .limit(BATCH_SIZE)
            .all()
        )

        remaining_slots = BATCH_SIZE - len(alert_articles)
        selected_ids = [article.id for article in alert_articles]

        other_articles = []

        if remaining_slots > 0:
            other_articles = (
                db.query(Article)
                .filter(
                    Article.llm_processed.is_(False),
                    Article.category.in_(CATEGORIES),
                    Article.original_description.isnot(None),
                    Article.original_description != "",
                    ~Article.id.in_(selected_ids)
                )
                .order_by(Article.published_at.desc())
                .limit(remaining_slots)
                .all()
            )

        articles = alert_articles + other_articles

        print(f"Articles selected: {len(articles)}")
        print(f"Unread-alert articles selected: {len(alert_articles)}")

        for index, article in enumerate(articles):
            if not article.original_description.strip():
                print(f"Skipped (empty description): {article.title}")
                skipped += 1
                continue

            try:
                result = analyze_with_retry(
                    title=article.title,
                    description=article.original_description,
                    category=article.category
                )

                article.summary = result["summary"]
                article.subcategory = result["subcategory"]
                article.importance = result["importance"]
                article.llm_processed = True

                db.commit()
                successful += 1

                print(f"Successfully processed: {article.title}")

                if index < len(articles) - 1:
                    time.sleep(REQUEST_DELAY_SECONDS)

            except Exception as e:
                db.rollback()
                failed += 1

                print(f"Failed to process: {article.title}")
                print("Error:", e)

        print("\n========== PROCESSING REPORT ==========")
        print("Total selected:", len(articles))
        print("Successfully processed:", successful)
        print("Failed:", failed)
        print("Skipped:", skipped)
        print("=======================================")

    finally:
        db.close()


if __name__ == "__main__":
    process_articles()
