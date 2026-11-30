
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.articles import router as articles_router
from app.scheduler.daily_scheduler import start_scheduler,stop_scheduler
from app.routes.watchlist import router as watchlist_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Start the daily scheduler when FastAPI starts
    start_scheduler()

    yield

    # Stop the scheduler when FastAPI shuts down
    stop_scheduler()


app = FastAPI(
    title="Daily Tech Intelligence Digest",
    description="API for collecting and analyzing technology news, AI updates, and vulnerabilities.",
    version="1.0.0",
    lifespan=lifespan
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000",
                    "https://daily-tech-intelligence-digest.vercel.app",],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(articles_router)
app.include_router(watchlist_router)


@app.get("/")
def home():
    return {
        "message": "Daily Tech Intelligence Digest API is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
