from app.database import Base, engine
from app.models import Article, Watchlist, Alert, SourceHealth

Base.metadata.create_all(bind=engine)

print("Database tables are ready.")