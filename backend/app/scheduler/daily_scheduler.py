
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from zoneinfo import ZoneInfo

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from app.collectors.tech_news import fetch_tech_news
from app.collectors.ai_updates import fetch_ai_updates
from app.collectors.vulnerabilities import fetch_nvd_vulnerabilities
from app.collectors.osv_vulnerabilities import fetch_osv_vulnerabilities
from app.services.article_processor import process_articles
from app.services.alert_service import generate_alerts


# Timezone
TIMEZONE = ZoneInfo("Asia/Kolkata")


# Create logs directory
LOG_DIR = Path(__file__).resolve().parents[2] / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

LOG_FILE = LOG_DIR / "daily_scheduler.log"


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        RotatingFileHandler(
            LOG_FILE,
            maxBytes=5 * 1024* 1024,
            backupCount=5,
            encoding="utf-8"
        ),
        logging.StreamHandler()

    ],
    force=True
)

logger = logging.getLogger(__name__)


# Daily workflow
def run_daily_workflow():

    logger.info("========== DAILY DIGEST WORKFLOW STARTED ==========")

    tasks = [
        ("Technology News", fetch_tech_news),
        ("AI Updates", fetch_ai_updates),
        ("Vulnerabilities", fetch_nvd_vulnerabilities),
        ("OSV Vulnerabilities", fetch_osv_vulnerabilities),
        ("AI Article Processing", process_articles),
        ("Watchlist Alert Generation", generate_alerts)
    ]

    failed_tasks = []

    for task_name, task_function in tasks:

        try:
            logger.info("Starting: %s", task_name)

            task_function()

            logger.info("Completed: %s", task_name)

        except Exception:
            logger.exception("Failed: %s", task_name)
            failed_tasks.append(task_name)

    logger.info("========== DAILY DIGEST WORKFLOW FINISHED ==========")

    if failed_tasks:
        logger.error("Tasks that failed: %s", ", ".join(failed_tasks))
    else:
        logger.info("All tasks completed successfully.")


# Scheduler
scheduler = BackgroundScheduler(timezone=TIMEZONE)


def start_scheduler():

    if scheduler.running:
        logger.info("Scheduler is already running.")
        return

    scheduler.add_job(
        run_daily_workflow,
        trigger=CronTrigger(
            hour=8,
            minute=0,
            timezone=TIMEZONE
        ),
        id="daily_digest_job",
        replace_existing=True,
        max_instances=1
    )

    scheduler.start()

    logger.info("Daily scheduler started. Next run: 8:00 AM Asia/Kolkata.")


def stop_scheduler():

    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("Daily scheduler stopped.")
