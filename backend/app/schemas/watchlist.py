from datetime import datetime

from pydantic import BaseModel, ConfigDict


class WatchlistCreate(BaseModel):
    technology: str


class WatchlistResponse(BaseModel):
    id: int
    technology: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AlertResponse(BaseModel):
    id: int
    watchlist_id: int
    article_id: int
    technology: str
    article_title: str
    article_url: str
    article_summary: str | None
    category: str
    is_read: bool
    created_at: datetime