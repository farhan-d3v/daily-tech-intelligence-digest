from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.watchlist import Watchlist, Alert
from app.schemas.watchlist import (
    WatchlistCreate,
    WatchlistResponse,
    AlertResponse,
)
from app.models.articles import Article

router = APIRouter(tags=["Watchlist and Alerts"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post(
    "/watchlist/",
    response_model=WatchlistResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_technology(data: WatchlistCreate, db: Session = Depends(get_db)):

    technology = data.technology.strip()

    if not technology:
        raise HTTPException(status_code=400, detail="Technology cannot be empty.")

    existing = db.query(Watchlist).filter(
        Watchlist.technology.ilike(technology)
    ).first()

    if existing:
        raise HTTPException(status_code=409, detail="Technology already exists.")

    item = Watchlist(technology=technology)
    db.add(item)
    db.commit()
    db.refresh(item)

    return item


@router.get("/watchlist/", response_model=list[WatchlistResponse])
def get_watchlist(db: Session = Depends(get_db)):
    return db.query(Watchlist).order_by(Watchlist.created_at.desc()).all()


@router.delete("/watchlist/{watchlist_id}")
def delete_technology(watchlist_id: int, db: Session = Depends(get_db)):

    item = db.query(Watchlist).filter(
        Watchlist.id == watchlist_id
    ).first()

    if not item:
        raise HTTPException(status_code=404, detail="Technology not found.")

    db.delete(item)
    db.commit()

    return {"message": "Technology removed from watchlist."}



@router.get("/alerts/", response_model=list[AlertResponse])
def get_alerts(db: Session = Depends(get_db)):

    results = (
        db.query(Alert, Watchlist, Article)
        .join(Watchlist, Alert.watchlist_id == Watchlist.id)
        .join(Article, Alert.article_id == Article.id)
        .filter(Alert.is_read.is_(False))
        .order_by(Alert.created_at.desc())
        .all()
    )

    return [
        {
            "id": alert.id,
            "watchlist_id": alert.watchlist_id,
            "article_id": alert.article_id,
            "technology": watchlist.technology,
            "article_title": article.title,
            "article_url": article.url,
            "article_summary": article.summary,
            "category": article.category,
            "is_read": alert.is_read,
            "created_at": alert.created_at,
        }
        for alert, watchlist, article in results
    ]

@router.patch("/alerts/{alert_id}/read")
def mark_alert_read(alert_id: int, db: Session = Depends(get_db)):

    alert = db.query(Alert).filter(Alert.id == alert_id).first()

    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found.")

    alert.is_read = True
    db.commit()

    return {"message": "Alert marked as read."}