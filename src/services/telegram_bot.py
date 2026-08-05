import logging

from telegram import Bot

logger = logging.getLogger(__name__)


class TelegramBot:
    def __init__(self, telegram_token: str, telegram_chat_id: str):
        self.telegram_chat_id = telegram_chat_id
        self.bot = Bot(token=telegram_token) if telegram_token else None

    async def send_notification(self, message: str):
        """Sends a text notification to your Telegram chat."""
        if not self.bot or not self.telegram_chat_id:
            logger.warning(f"Telegram not configured. Logged message: {message}")
            return

        try:
            logger.info("Sending Telegram notification...")
            await self.bot.send_message(chat_id=self.telegram_chat_id, text=message)
        except Exception as e:  # noqa: BLE001
            logger.error(f"Failed to send Telegram notification: {e}")
