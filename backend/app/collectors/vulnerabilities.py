import requests
from datetime import datetime, timedelta, timezone
from app.database import SessionLocal
from app.models.articles import Article

NVD_API_URL = "https://services.nvd.nist.gov/rest/json/cves/2.0"



def fetch_nvd_vulnerabilities():

    now = datetime.now(timezone.utc)
    last24_hr = now - timedelta(hours=24)

    print("Current UTC time:", now)
    print("24-hour cutoff:", last24_hr)


    db = SessionLocal()
    seen_urls = set()

    params = {
    "pubStartDate": last24_hr.strftime("%Y-%m-%dT%H:%M:%S.000Z"),
    "pubEndDate": now.strftime("%Y-%m-%dT%H:%M:%S.000Z")
}
    response = requests.get(
       NVD_API_URL,
      params=params,
      timeout=30
      )
    print("HTTP Status:", response.status_code)
    response.raise_for_status()


    data = response.json()


    print("Total vulnerabilities received:", len(data["vulnerabilities"]))
    for item in data["vulnerabilities"]:
        first_cve = item["cve"]
        # Skip rejected or withdrawn CVE records
        vuln_status = first_cve.get("vulnStatus", "").strip().lower()

        if vuln_status in ["rejected", "withdrawn"]:
         print(
           f"Skipping {vuln_status} CVE:",
          first_cve["id"]
         )
         continue
        print("CVE ID:", first_cve["id"])
        description = first_cve["descriptions"][0]["value"]
        title = f"{first_cve['id']} - {description[:450]}"
        print("Description:", description)

        metrics = first_cve.get("metrics", {})
        cvss_score = None
        severity = None

        for version in ["cvssMetricV40", "cvssMetricV31", "cvssMetricV30", "cvssMetricV2"]:
          if metrics.get(version):
            metric = metrics[version][0]
            cvss_data = metric.get("cvssData",{})

            cvss_score = cvss_data.get("baseScore")
            severity = cvss_data.get("baseSeverity") or metric.get("baseSeverity")

            break

        print("CVSS Score:", cvss_score)
        print("Severity:", severity)

        affected = first_cve.get("affected", [])
        product_name = None

        if affected:
            affected_data = affected[0].get("affectedData", [])
            if affected_data:
                product_name = affected_data[0].get("product")

        print("Affected Product:", product_name)

        published_at = datetime.fromisoformat(
            first_cve.get("published")
        ).replace(tzinfo=timezone.utc)
        print("Published At:", published_at)

        cve_url = f"https://nvd.nist.gov/vuln/detail/{first_cve['id']}"
        print("CVE URL:", cve_url)

        if cve_url in seen_urls:
            print("Duplicate in current run, skipping:", first_cve["id"])
            continue
        seen_urls.add(cve_url)

        existing_article = db.query(Article).filter(
            Article.url == cve_url
        ).first()

        if existing_article:
            print("Already exists in database, skipping:", first_cve["id"])
            continue
        article = Article(
                title=title,
                source="NVD",
                category="vulnerability",
                url=cve_url,
                published_at=published_at,
                original_description=description,
                summary=None,
                cve_id=first_cve["id"],
                cvss=cvss_score,
                severity=severity,
                affected_product=product_name,
    )

        db.add(article)
        db.commit()
        print("Vulnerabilities saved successfully!")




if __name__ == "__main__":

 fetch_nvd_vulnerabilities()