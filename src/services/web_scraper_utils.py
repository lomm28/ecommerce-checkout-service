import asyncio
import logging

from playwright.async_api import Page

from src.core import settings
from src.services import WebScraper
from src.services.items_storage import ItemsLocalStorage
from src.services.telegram_bot import TelegramBot

logger = logging.getLogger(__name__)


class WebScraperUtils:
    def __init__(self, items_storage: ItemsLocalStorage):
        self.scraper = WebScraper()
        self.telegram_bot = TelegramBot(
            telegram_token=settings.TELEGRAM_TOKEN,
            telegram_chat_id=settings.TELEGRAM_CHAT_ID,
        )
        self.page: Page | None = None
        self.items_storage = items_storage

    async def add_item_to_cart(self, item: str):
        item_url = f"{settings.TARGET_URL}/{item}"
        logger.info(f"Navigating to product page: {item_url}")
        await self.page.goto(item_url)

        add_to_cart_btn = "button.btn-primary.buy"

        if await self.page.is_visible(add_to_cart_btn):
            is_disabled = await self.page.get_attribute(add_to_cart_btn, "disabled")

            if not is_disabled:
                logger.info("Item in stock! Attempting to add to cart...")
                await self.page.click(add_to_cart_btn)

                self.items_storage.add_item(item)
                # Trigger Telegram notification
                await self.telegram_bot.send_notification(
                    "🚨 SUCCESS: Item has been successfully added to your cart!"
                )

            else:
                logger.info("Item is currently out of stock.")
        else:
            logger.warning("Could not find the Add to Cart button.")

    async def check_availability(self) -> bool:
        """Checks if the item is available for purchase."""

        catalog_url = f"{settings.TARGET_URL}/catalog.html"
        await self.page.goto(catalog_url, wait_until="domcontentloaded")

        for item, val in self.items_storage.get_items():
            if val.get("added_to_cart", False):
                logger.info(f"Item already added to cart: {item}")
                continue

            locator = self.page.locator(f"a[href*='{item}']")

            try:
                await locator.first.wait_for(state="visible", timeout=30000)
            except TimeoutError:
                logger.warning(f"⚠️ Item not found in catalog: {item}")
                continue

            if await locator.count() == 0:
                logger.warning(f"⚠️ Item not found in catalog: {item}")
                continue

            is_out_of_stock = await locator.first.evaluate(
                "el => el.classList.contains('nostock')"
            )

            if not is_out_of_stock:
                self.items_storage.mark_as_available(item)
                logger.info(f"✅ Item available: {item}")
            else:
                logger.info(f"❌ Item out of stock: {item}")

    async def run_scraper(self):
        self.page = await self.scraper.init_browser(headless=False)

        try:
            await self.check_availability()

            if self.items_storage.has_available_items():
                await self.login()
                # Navigate to the Product Pages & Add them to Cart
                for item, val in self.items_storage.get_items():
                    if val["added_to_cart"]:
                        continue

                    logger.info(
                        f"Processing item: {item}, Already added to cart: {val['added_to_cart']}"
                    )

                    await self.add_item_to_cart(item)
            else:
                logger.info("No items available to add to cart at this time.")
        except Exception as e:  # noqa: BLE001
            error_msg = f"❌ An error occurred during execution: {e}"
            logger.error(error_msg)
            await self.telegram_bot.send_notification(error_msg)
        finally:
            # Ensure browser is always closed, regardless of outcome
            await asyncio.sleep(10)
            await self.scraper.close_browser()
            self.page = None

    async def login(self):
        # 1. Navigate to the target e-commerce site
        logger.info(f"Navigating to {settings.TARGET_URL}...")
        await self.page.goto(
            f"{settings.TARGET_URL}/login.php", wait_until="domcontentloaded"
        )

        # 2. Perform Login Flow
        logger.info("Attempting login...")

        await self.page.fill("input[type='email']", settings.USER_EMAIL)
        await self.page.fill("input[type='password']", settings.USER_PASSWORD)
        await self.page.get_by_role("button", name="Увійти").click()

        # Wait for navigation or a specific post-login element to confirm success
        await self.page.wait_for_timeout(3000)
