
import requests

from datetime import datetime, timedelta, timezone

from app.database import SessionLocal
from app.models.articles import Article
from app.services.source_health_service import record_source_health


NVD_API_URL = "https://services.nvd.nist.gov/rest/json/cves/2.0"


def fetch_nvd_vulnerabilities():

    now = datetime.now(timezone.utc)
    last24_hr = now - timedelta(hours=24)

    print("Current UTC time:", now)
    print("24-hour cutoff:", last24_hr)

    db = SessionLocal()

    seen_urls = set()
    inserted_count = 0
    recent_count = 0
    latest_published_at = None
    total_fetched = 0

    params = {
        "pubStartDate": last24_hr.strftime("%Y-%m-%dT%H:%M:%S.000Z"),
        "pubEndDate": now.strftime("%Y-%m-%dT%H:%M:%S.000Z"),
    }

    try:
        response = requests.get(
            NVD_API_URL,
            params=params,
            timeout=30,
        )

        print("HTTP Status:", response.status_code)

        response.raise_for_status()

        data = response.json()
        vulnerabilities = data.get("vulnerabilities", [])

        total_fetched = len(vulnerabilities)

        print("Total vulnerabilities received:", total_fetched)

        for item in vulnerabilities:

            first_cve = item["cve"]

            published_at = datetime.fromisoformat(
                first_cve["published"].replace("Z", "+00:00")
            ).astimezone(timezone.utc)

            if (
                latest_published_at is None
                or published_at > latest_published_at
            ):
                latest_published_at = published_at

            vuln_status = first_cve.get(
                "vulnStatus", ""
            ).strip().lower()

            if vuln_status in ["rejected", "withdrawn"]:
                print("Skipping rejected/withdrawn CVE:", first_cve["id"])
                continue

            recent_count += 1

            cve_id = first_cve["id"]

            descriptions = first_cve.get("descriptions", [])
            description = next(
                (
                    d["value"]
                    for d in descriptions
                    if d.get("lang") == "en"
                ),
                descriptions[0]["value"] if descriptions else ""
            )

            if not description:
                print("Skipping CVE without description:", cve_id)
                continue

            title = f"{cve_id} - {description[:450]}"

            metrics = first_cve.get("metrics", {})

            cvss_score = None
            severity = None

            for version in [
                "cvssMetricV40",
                "cvssMetricV31",
                "cvssMetricV30",
                "cvssMetricV2",
            ]:
                if metrics.get(version):
                    metric = metrics[version][0]
                    cvss_data = metric.get("cvssData", {})

                    cvss_score = cvss_data.get("baseScore")
                    severity = (
                        cvss_data.get("baseSeverity")
                        or metric.get("baseSeverity")
                    )
                    break

            affected = first_cve.get("affected", [])
            product_name = None

            if affected:
                affected_data = affected[0].get("affectedData", [])
                if affected_data:
                    product_name = affected_data[0].get("product")

            cve_url = f"https://nvd.nist.gov/vuln/detail/{cve_id}"

            if cve_url in seen_urls:
                continue

            seen_urls.add(cve_url)

            existing_article = db.query(Article).filter(
                Article.url == cve_url
            ).first()

            if existing_article:
                continue

            article = Article(
                title=title,
                source="NVD",
                category="vulnerability",
                url=cve_url,
                published_at=published_at,
                original_description=description,
                summary=None,
                cve_id=cve_id,
                cvss=cvss_score,
                severity=severity,
                affected_product=product_name,
            )

            db.add(article)
            inserted_count += 1

            print("New vulnerability added:", cve_id)

        db.commit()

        record_source_health(
            source_name="NVD",
            category="vulnerability",
            source_url=NVD_API_URL,
            fetch_status="success",
            total_fetched=total_fetched,
            recent_articles=recent_count,
            inserted_articles=inserted_count,
            latest_published_at=latest_published_at,
        )

        print("\nNVD SOURCE REPORT")
        print("Total fetched:", total_fetched)
        print("Recent valid vulnerabilities:", recent_count)
        print("New articles inserted:", inserted_count)

    except Exception as error:

        db.rollback()

        print("NVD collection failed:", error)

        record_source_health(
            source_name="NVD",
            category="vulnerability",
            source_url=NVD_API_URL,
            fetch_status="failed",
            total_fetched=0,
            recent_articles=recent_count,
            inserted_articles=0,
            error_message=str(error),
        )

    finally:
        db.close()


if __name__ == "__main__":
    fetch_nvd_vulnerabilities()
