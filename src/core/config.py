from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        # Use top level .env file (one level above ./backend/)
        env_file=".env",
        env_ignore_empty=True,
        extra="ignore",
    )

    TELEGRAM_TOKEN: str = Field(validation_alias="TELEGRAM_BOT_TOKEN")
    TELEGRAM_CHAT_ID: str
    TARGET_URL: str = Field(validation_alias="WEBSITE_URL")
    USER_EMAIL: str = Field(validation_alias="WEBSITE_USERNAME")
    USER_PASSWORD: str = Field(validation_alias="WEBSITE_PASSWORD")
    RAW_WEBSITE_ITEMS: str = Field(validation_alias="WEBSITE_ITEMS")
    SCRAPER_JOB_INTERVAL: int = 3
    LOG_LEVEL: str = "INFO"


settings = Settings()
