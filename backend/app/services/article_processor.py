
import time

from google.genai import errors
from sqlalchemy import func

from app.database import SessionLocal
from app.models.articles import Article
from app.models.watchlist import Alert
from app.services.gemini_service import analyze_article


BATCH_SIZE = 5
REQUEST_DELAY_SECONDS = 2

CATEGORIES = [
    "tech_news",
    "ai_updates",
    "vulnerability",
]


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

        def pending_query(category):
            return db.query(Article).filter(
                Article.llm_processed.is_(False),
                Article.category == category,
                Article.original_description.isnot(None),
                func.trim(Article.original_description) != ""
            )

        def get_pending_articles(
            category,
            limit,
            alerts_only=False
        ):
            if limit <= 0:
                return []

            query = pending_query(category)

            if selected_ids:
                query = query.filter(
                    ~Article.id.in_(selected_ids)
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

        # Count eligible pending articles in each category.
        pending_counts = {
            category: pending_query(category).count()
            for category in CATEGORIES
        }

        # Give every category with pending articles one slot.
        allocations = {
            category: 1 if pending_counts[category] > 0 else 0
            for category in CATEGORIES
        }

        remaining_slots = BATCH_SIZE - sum(allocations.values())

        # Allocate remaining slots to the largest backlogs.
        while remaining_slots > 0:
            available_categories = [
                category
                for category in CATEGORIES
                if allocations[category] < pending_counts[category]
            ]

            if not available_categories:
                break

            category = max(
                available_categories,
                key=lambda item: (
                    pending_counts[item] - allocations[item]
                )
            )

            allocations[category] += 1
            remaining_slots -= 1

        print("\n========== BACKLOG REPORT ==========")

        for category in CATEGORIES:
            print(
                f"{category}: "
                f"{pending_counts[category]} pending, "
                f"{allocations[category]} allocated"
            )

        print("====================================")

        # Select articles using the calculated allocation.
        for category in CATEGORIES:
            limit = allocations[category]

            if limit <= 0:
                continue

            # Prioritize unread watchlist-alert articles.
            category_articles = get_pending_articles(
                category,
                limit,
                alerts_only=True
            )

            remaining = limit - len(category_articles)

            # Fill remaining category slots with newest articles.
            if remaining > 0:
                category_articles += get_pending_articles(
                    category,
                    remaining,
                    alerts_only=False
                )

            for article in category_articles:
                if article.id not in selected_ids:
                    selected_articles.append(article)
                    selected_ids.add(article.id)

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
