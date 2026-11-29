
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.articles import Article
from app.schemas.article import ArticleResponse
from app.models.source_health import SourceHealth

router = APIRouter(
    prefix="/articles",
    tags=["Articles"]
)


# Database session dependency
def get_db():

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()


# Get all articles
@router.get("/", response_model=list[ArticleResponse])
def get_articles(
    skip:int = Query(default=0, ge=0),

    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db)
):

    articles = db.query(Article).order_by(
        Article.published_at.desc()
    ).offset(skip).limit(limit).all()

    return articles


# Get top 5 important articles
@router.get("/top", response_model=list[ArticleResponse])
def get_top_articles(
    db: Session = Depends(get_db)
):

    articles = db.query(Article).filter(
        Article.importance.isnot(None),
        Article.llm_processed == True
    ).order_by(
        Article.importance.desc(),
        Article.published_at.desc()
    ).limit(5).all()

    return articles


# Get technology news
@router.get("/tech-news", response_model=list[ArticleResponse])
def get_tech_news(
    skip: int= Query(default=0,ge=0),
    limit: int = Query(default=20,ge=1, le =100),

    db: Session = Depends(get_db)
):

    return db.query(Article).filter(
        Article.category == "tech_news"
    ).order_by(
        Article.published_at.desc()
    ).offset(skip).limit(limit).all()


# Get AI updates
@router.get("/ai-updates", response_model=list[ArticleResponse])
def get_ai_updates(
    skip: int = Query(default=0,ge=0),
    limit: int = Query(default = 20,ge = 1,le=100 ),
    db: Session = Depends(get_db)
):

    return db.query(Article).filter(
        Article.category == "ai_updates"
    ).order_by(
        Article.published_at.desc()
    ).offset(skip).limit(limit).all()


# Get vulnerabilities
@router.get("/vulnerabilities", response_model=list[ArticleResponse])
def get_vulnerabilities(
    skip: int = Query(default=0,ge=0),
    limit: int= Query(default=20,ge=1,le=100),
    db: Session = Depends(get_db)
):

     return db.query(Article).filter(
        Article.category == "vulnerability"
    ).order_by(
        Article.published_at.desc()
    ).offset(skip).limit(limit).all()

# Get source freshness and collection status
@router.get("/source-health")
def get_source_health(
    db: Session = Depends(get_db)
):

    sources = db.query(SourceHealth).order_by(
        SourceHealth.category,
        SourceHealth.source_name
    ).all()

    return [
        {
            "source_name": source.source_name,
            "category": source.category,
            "source_url": source.source_url,
            "fetch_status": source.fetch_status,
            "last_checked_at": source.last_checked_at,
            "last_successful_fetch_at": source.last_successful_fetch_at,
            "latest_published_at": source.latest_published_at,
            "total_fetched": source.total_fetched,
            "recent_articles": source.recent_articles,
            "inserted_articles": source.inserted_articles,
            "error_message": source.error_message,
        }
        for source in sources
    ]