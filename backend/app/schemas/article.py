
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict


class ArticleResponse(BaseModel):

    id: int
    title: str
    source: str
    category: str
    subcategory: str | None = None
    url: str
    published_at: datetime

    summary: str | None = None
    importance: int | None = None

    cve_id: str | None = None
    cvss: Decimal | None = None
    severity: str | None = None
    affected_product: str | None = None
    exploited_in_wild: bool = False

    llm_processed: bool

    model_config = ConfigDict(from_attributes=True)
