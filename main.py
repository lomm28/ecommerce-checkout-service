import asyncio
import logging

from apscheduler.schedulers.asyncio import AsyncIOScheduler

from src.core import settings, setup_logging
from src.services import ItemsLocalStorage, WebScraperUtils

setup_logging()

logger = logging.getLogger(__name__)


async def main():
    # 1. Initialize the AsyncIO scheduler
    scheduler = AsyncIOScheduler()
    items_storage = ItemsLocalStorage()
    web_scraper_utils = WebScraperUtils(items_storage=items_storage)

    # 2. Add your job (runs at intervals defined in settings.SCRAPER_JOB_INTERVAL)
    scheduler.add_job(
        web_scraper_utils.run_scraper,
        "interval",
        minutes=settings.SCRAPER_JOB_INTERVAL,
        max_instances=1,
        misfire_grace_time=60,
    )

    # 3. Start the scheduler
    scheduler.start()
    logger.info("Async Scheduler started. Press Ctrl+C to exit.")

    # 4. Keep the main event loop running indefinitely
    try:
        while True:
            await asyncio.sleep(1)
    except (KeyboardInterrupt, SystemExit):
        pass


if __name__ == "__main__":
    asyncio.run(main())
