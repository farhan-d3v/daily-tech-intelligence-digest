import feedparser
from app.database import SessionLocal
from app.models.articles import Article
from email.utils import parsedate_to_datetime
from datetime import datetime,timedelta,timezone
from sqlalchemy import func, or_

RSS_FEEDS = {
    "The Hacker News": "https://feeds.feedburner.com/TheHackersNews",
    "TechCrunch": "https://techcrunch.com/feed/"
}
def fetch_tech_news():
   for source, rss_url in RSS_FEEDS.items():
    feed = feedparser.parse(rss_url)
    print(f"\nFetching from: {source}")
    print("Total articles found:", len(feed.entries))
    db = SessionLocal()

    now = datetime.now(timezone.utc)
    last_24_hours = now - timedelta(hours=24)
    countofarticlepassed =0
    inserted_count = 0


    for entry in feed.entries:
         published = entry.get("published")
         if not published:
            continue
         published_date = parsedate_to_datetime(published)
         if published_date < last_24_hours:
            continue

         print("Title:", entry.get("title", "No title"))
         print("URL:", entry.get("link", "No URL"))
         print("Published:", entry.get("published", "No publication date"))
         print("Summary:", entry.get("summary","no summary available"))
         print("-" * 50)


         countofarticlepassed += 1
         title = entry.get("title")
         url = entry.get("link")
         if not title or not url:
            continue

         article = Article(
            title=title,
            source=source,
            category="tech_news",
            url=url,
            published_at=published_date,
            orginal_description=entry.get("summary", ""),
            summary=None,
        )

         existing_article = db.query(Article).filter(
    or_(
        Article.url == article.url,
        func.lower(Article.title) == article.title.lower()
    )
).first()

         if not existing_article:
            db.add(article)
            inserted_count += 1
            print("new article added:", article.title)
         else:
            print("Article already exists:", article.title)

    print("articles passed date:",countofarticlepassed)
    print("inserted articles:",inserted_count)

    db.commit()
    db.close()

if __name__ == "__main__":
    fetch_tech_news()