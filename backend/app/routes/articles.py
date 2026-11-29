
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.articles import Article
from app.schemas.article import ArticleResponse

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
