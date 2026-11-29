from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    Boolean,
    Numeric,
    func,
)

from app.database import Base

class Article(Base):
    __tablename__ = "articles"

    id = Column(Integer,primary_key=True, index=True)

    title = Column(String(500), nullable=False)
    source = Column(String(150), nullable=False)

    category = Column(String(50), nullable=False)
    subcategory = Column(String(100), nullable=True)
    url = Column(String(2048), unique=True, nullable=False, index=True)

    published_at = Column(DateTime(timezone=True),nullable=False)
    summary = Column(Text)
    original_description = Column(Text)
    importance = Column(Integer)

     # Vulnerability information
    cve_id = Column(String(30), nullable=True)
    cvss = Column(Numeric(3, 1), nullable=True)
    severity = Column(String(20), nullable=True)
    affected_product = Column(String(255), nullable=True)
    exploited_in_wild = Column(Boolean, default=False, nullable=False)

    # AI processing status
    llm_processed = Column(Boolean, default=False, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
