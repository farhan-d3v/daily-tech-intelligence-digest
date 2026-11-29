
from sqlalchemy import Column, Integer, String, Text, DateTime
from app.database import Base


class SourceHealth(Base):
    __tablename__ = "source_health"

    id = Column(Integer, primary_key=True, index=True)

    source_name = Column(String(150), unique=True, nullable=False)
    category = Column(String(50), nullable=False)
    source_url = Column(String(2048), nullable=False)

    last_checked_at = Column(DateTime(timezone=True), nullable=False)
    last_successful_fetch_at = Column(DateTime(timezone=True), nullable=True)
    latest_published_at = Column(DateTime(timezone=True), nullable=True)

    total_fetched = Column(Integer, default=0, nullable=False)
    recent_articles = Column(Integer, default=0, nullable=False)
    inserted_articles = Column(Integer, default=0, nullable=False)

    fetch_status = Column(String(20), nullable=False)
    error_message = Column(Text, nullable=True)
