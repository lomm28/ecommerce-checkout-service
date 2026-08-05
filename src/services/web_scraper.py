import logging

from playwright.async_api import Page, async_playwright
from seleniumbase import cdp_driver

logger = logging.getLogger(__name__)


class WebScraper:
    def __init__(self):
        self.playwright = None
        self.browser = None
        self.driver = None

    async def init_browser(self, headless: bool = False) -> Page:
        """Initializes Playwright and opens a new browser page."""
        logger.info("Launching browser...")

        self.driver = await cdp_driver.start_async(headless=headless)
        endpoint_url = self.driver.get_endpoint_url()
        logger.info(f"Connected to SeleniumBase CDP endpoint: {endpoint_url}")
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.connect_over_cdp(endpoint_url)

        page = self.browser.contexts[0].pages[0]

        return page

    async def close_browser(self):
        """Gracefully closes the browser and stops Playwright."""
        logger.info("Closing browser...")
        if self.browser:
            await self.browser.close()
            self.browser = None
        if self.playwright:
            await self.playwright.stop()
            self.playwright = None
        if self.driver:
            self.driver.quit()
            self.driver = None
