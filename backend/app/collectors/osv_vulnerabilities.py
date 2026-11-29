
import csv
from datetime import datetime, timedelta, timezone

import requests
from sqlalchemy import func

from app.database import SessionLocal
from app.models.articles import Article
from app.services.source_health_service import record_source_health


OSV_INDEX_URL = (
    "https://storage.googleapis.com/osv-vulnerabilities/modified_id.csv"
)

OSV_RECORD_BASE_URL = (
    "https://storage.googleapis.com/osv-vulnerabilities"
)

OSV_WEBSITE_URL = "https://osv.dev/vulnerability/"


def parse_timestamp(value):
    if not value:
        return None

    return datetime.fromisoformat(
        value.replace("Z", "+00:00")
    ).astimezone(timezone.utc)


def fetch_osv_vulnerabilities():
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(hours=24)

    db = SessionLocal()

    total_fetched = 0
    recent_count = 0
    inserted_count = 0
    latest_published_at = None

    try:
        with requests.Session() as session:

            # Read the reverse-chronological OSV index.
            response = session.get(
                OSV_INDEX_URL,
                stream=True,
                timeout=30,
            )
            response.raise_for_status()

            reader = csv.reader(
                line.decode("utf-8") if isinstance(line, bytes) else line
                for line in response.iter_lines()
                if line
            )

            for row in reader:
                if total_fetched >= 20:
                 break
                if len(row) < 2:
                    continue

                modified_at = parse_timestamp(row[0])

                # The index is newest first.
                # Stop when records are older than our 24-hour window.
                if modified_at is None or modified_at < cutoff:
                    break

                record_path = row[1].strip()
                if "/" not in record_path:
                    continue

                total_fetched += 1

                record_url = (
                    f"{OSV_RECORD_BASE_URL}/{record_path}.json"
                )

                record_response = session.get(
                    record_url,
                    timeout=30,
                )
                record_response.raise_for_status()

                data = record_response.json()

                # Ignore withdrawn vulnerabilities.
                if data.get("withdrawn"):
                    continue

                published_at = parse_timestamp(
                    data.get("published") or data.get("modified")
                )

                if published_at is None or published_at < cutoff:
                    continue

                if published_at > now:
                    continue

                recent_count += 1

                osv_id = data.get("id")
                if not osv_id:
                    continue

                summary = data.get("summary") or ""
                description = data.get("details") or summary

                if not description:
                    continue

                title = f"{osv_id} - {summary or description[:450]}"
                title = title[:500]

                article_url = f"{OSV_WEBSITE_URL}{osv_id}"

                # Find a CVE alias when one exists.
                aliases = data.get("aliases", [])
                cve_id = next(
                    (
                        alias for alias in aliases
                        if alias.startswith("CVE-")
                    ),
                    osv_id if osv_id.startswith("CVE-") else None,
                )

                # Extract an affected package or repository name.
                product_name = None

                for affected in data.get("affected", []):
                    package = affected.get("package", {})
                    product_name = package.get("name")

                    if not product_name:
                        for version_range in affected.get("ranges", []):
                            repo = version_range.get("repo", "")
                            if repo:
                                product_name = repo.rstrip("/").split("/")[-1]
                                break

                    if product_name:
                        break

                # Deduplicate using both URL and title.
                existing_url = (
                    db.query(Article)
                    .filter(Article.url == article_url)
                    .first()
                )

                existing_title = (
                    db.query(Article)
                    .filter(
                        func.lower(Article.title) == title.lower()
                    )
                    .first()
                )

                if existing_url or existing_title:
                    continue

                article = Article(
                    title=title,
                    source="OSV.dev",
                    category="vulnerability",
                    url=article_url,
                    published_at=published_at,
                    original_description=description,
                    summary=None,
                    cve_id=cve_id,
                    cvss=None,
                    severity=None,
                    affected_product=product_name,
                )

                db.add(article)
                inserted_count += 1

                if (
                    latest_published_at is None
                    or published_at > latest_published_at
                ):
                    latest_published_at = published_at

                print("New OSV vulnerability:", osv_id)

            response.close()

        db.commit()

        record_source_health(
            source_name="OSV.dev",
            category="vulnerability",
            source_url=OSV_INDEX_URL,
            fetch_status="success",
            total_fetched=total_fetched,
            recent_articles=recent_count,
            inserted_articles=inserted_count,
            latest_published_at=latest_published_at,
        )

        print("\nOSV SOURCE REPORT")
        print("Records checked:", total_fetched)
        print("Recent vulnerabilities:", recent_count)
        print("New articles inserted:", inserted_count)

    except Exception as error:
        db.rollback()

        print("OSV collection failed:", error)

        record_source_health(
            source_name="OSV.dev",
            category="vulnerability",
            source_url=OSV_INDEX_URL,
            fetch_status="failed",
            total_fetched=total_fetched,
            recent_articles=recent_count,
            inserted_articles=0,
            error_message=str(error),
        )

    finally:
        db.close()


if __name__ == "__main__":
    fetch_osv_vulnerabilities()
