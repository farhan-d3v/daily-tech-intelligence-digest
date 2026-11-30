
import time
from google.genai import errors
from sqlalchemy import func

from app.database import SessionLocal
from app.models.articles import Article
from app.models.watchlist import Alert
from app.services.gemini_service import analyze_article


BATCH_SIZE = 5
REQUEST_DELAY_SECONDS = 2

CATEGORY_LIMITS = {
    "tech_news": 2,
    "ai_updates": 2,
    "vulnerability": 1,
}

CATEGORIES = list(CATEGORY_LIMITS.keys())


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

        selected_articles = []
        selected_ids = set()

        def get_pending_articles(
            category,
            limit,
            alerts_only=False,
            exclude_ids=None
        ):
            if limit <= 0:
                return []

            query = db.query(Article).filter(
                Article.llm_processed.is_(False),
                Article.category == category,
                Article.original_description.isnot(None),
                func.trim(Article.original_description) != ""
            )

            excluded_ids = set(selected_ids)

            if exclude_ids:
                excluded_ids.update(exclude_ids)

            if excluded_ids:
                query = query.filter(
                    ~Article.id.in_(excluded_ids)
                )

            if alerts_only:
                query = query.filter(
                    Article.id.in_(alert_article_ids)
                )

            return (
                query
                .order_by(Article.published_at.desc())
                .limit(limit)
                .all()
            )

        # Allocate the target number of articles for each category.
        for category, category_limit in CATEGORY_LIMITS.items():

            category_articles = get_pending_articles(
                category,
                category_limit,
                alerts_only=True
            )

            remaining = category_limit - len(category_articles)

            if remaining > 0:
                category_articles += get_pending_articles(
                    category,
                    remaining,
                    alerts_only=False,
                    exclude_ids=[
                        article.id for article in category_articles
                    ]
                )

            for article in category_articles:
                if article.id not in selected_ids:
                    selected_articles.append(article)
                    selected_ids.add(article.id)

        # Fill unused slots from any category with pending articles.
        remaining_slots = BATCH_SIZE - len(selected_articles)

        if remaining_slots > 0:
            for category in CATEGORIES:
                if remaining_slots <= 0:
                    break

                extra_articles = get_pending_articles(
                    category,
                    remaining_slots,
                    alerts_only=True
                )

                for article in extra_articles:
                    selected_articles.append(article)
                    selected_ids.add(article.id)
                    remaining_slots -= 1

                if remaining_slots <= 0:
                    break

                extra_articles = get_pending_articles(
                    category,
                    remaining_slots,
                    alerts_only=False
                )

                for article in extra_articles:
                    if article.id not in selected_ids:
                        selected_articles.append(article)
                        selected_ids.add(article.id)
                        remaining_slots -= 1

                    if remaining_slots <= 0:
                        break

        print("\n========== SELECTION REPORT ==========")
        print("Total selected:", len(selected_articles))

        for category in CATEGORIES:
            count = sum(
                1 for article in selected_articles
                if article.category == category
            )
            print(f"{category}: {count}")

        print("======================================")

        # Process selected articles.
        for index, article in enumerate(selected_articles):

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

            except Exception as e:
                db.rollback()
                failed += 1

                print(f"Failed to process: {article.title}")
                print("Error:", e)

            if index < len(selected_articles) - 1:
                time.sleep(REQUEST_DELAY_SECONDS)

        print("\n========== PROCESSING REPORT ==========")
        print("Total selected:", len(selected_articles))
        print("Successfully processed:", successful)
        print("Failed:", failed)
        print("Skipped:", skipped)
        print("=======================================")

    finally:
        db.close()


if __name__ == "__main__":
    process_articles()
