
from sqlalchemy import text
from app.database import engine,Base
from sqlalchemy import func
from app.models.articles import Article

Base.metadata.create_all(bind=engine)
print("Articles table created (or already exists).")


try:
    with engine.connect() as connection:
       result = connection.execute(text("""
        SELECT LOWER(title), COUNT(*)
        FROM articles
        GROUP BY LOWER(title)
        HAVING COUNT(*) > 1
    """))

    duplicates = result.fetchall()
    print("Duplicate titles:", len(duplicates))

except Exception as error:
    print("Database connection failed!")
    print(error)

finally:
    engine.dispose()

