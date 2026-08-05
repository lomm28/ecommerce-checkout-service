# Checkout Service (Python)

Automated checkout helper that periodically checks product availability on a target website, attempts to add available items to cart, and sends Telegram notifications about important events.

## What This Service Does

- Loads a configured list of product item IDs from environment variables.
- Runs a scheduled scraping job every N minutes.
- Opens the catalog page and checks whether each target item is in stock.
- Logs into the website (only when at least one item is available).
- Navigates to each available product page and clicks Add to Cart.
- Sends Telegram alerts on success and on runtime errors.

## High-Level Flow

```mermaid
flowchart TD
		A[Scheduler Tick] --> B[Open Browser Session]
		B --> C[Check Catalog Availability]
		C --> D{Any Available Items?}
		D -- No --> E[Log and Exit Run]
		D -- Yes --> F[Login]
		F --> G[Open Product Page]
		G --> H{Add to Cart Enabled?}
		H -- Yes --> I[Add Item to Cart + Notify Telegram]
		H -- No --> J[Log Out-of-Stock]
		I --> K[Close Browser]
		J --> K
		E --> K
```

## Project Structure

- `main.py`: Service entrypoint. Initializes logging, scheduler, and periodic job.
- `src/core/config.py`: Environment-based settings via pydantic-settings.
- `src/core/logger.py`: Logging configuration.
- `src/services/items_storage.py`: In-memory item state tracking.
- `src/services/web_scraper.py`: Browser bootstrap and lifecycle management.
- `src/services/web_scraper_utils.py`: Business workflow (availability check, login, add to cart).
- `src/services/telegram_bot.py`: Telegram notification wrapper.
- `tests/`: Unit tests for storage and fixtures.

## Requirements

- Python 3.13+
- Linux/macOS/Windows environment that can run Chromium for Playwright
- Network access to:
	- Target e-commerce website
	- Telegram Bot API

## Installation

This repository is configured with `pyproject.toml` and works well with `uv`.

1. Install dependencies:

```bash
uv sync
```

2. Install Playwright browser binaries:

```bash
uv run playwright install chromium
```

3. (Linux) If browser startup fails, install missing system libs. 

```bash
sudo apt install libgtk-3-dev libnotify-dev libgconf-2-4 libnss3 libxss1 libasound2 libgstreamer-plugins-bad1.0-0 gstreamer1.0-libav -y
```

## Configuration

Create a `.env` file in the project root.

### Required Variables

- `TELEGRAM_BOT_TOKEN`: Telegram bot token.
- `TELEGRAM_CHAT_ID`: Destination chat ID for notifications.
- `WEBSITE_URL`: Base URL of the target website.
- `WEBSITE_USERNAME`: Login email/username.
- `WEBSITE_PASSWORD`: Login password.
- `WEBSITE_ITEMS`: Comma-separated item IDs, for example `item_1,item_2,item_3`.

### Optional Variables

- `SCRAPER_JOB_INTERVAL`: Interval in minutes between scraping runs (default: `3`).
- `LOG_LEVEL`: Logging level (default: `INFO`).

### Example `.env`

```dotenv
TELEGRAM_BOT_TOKEN=123456:ABC...
TELEGRAM_CHAT_ID=123456789
WEBSITE_URL=https://example-store.com
WEBSITE_USERNAME=user@example.com
WEBSITE_PASSWORD=super-secret
WEBSITE_ITEMS=item_1,item_2,item_3
SCRAPER_JOB_INTERVAL=3
LOG_LEVEL=INFO
```

## Running The Service

Start the scheduler-driven worker:

```bash
uv run python main.py
```

Behavior:

- The scheduler runs `run_scraper` every `SCRAPER_JOB_INTERVAL` minutes.
- Each run opens a browser session, checks availability, and closes the browser in `finally`.
- Errors are logged and also sent to Telegram.

Stop with `Ctrl+C`.

## Running Tests

Run unit tests:

```bash
uv run pytest
```

Current tests cover item storage behavior and environment-driven initialization.

## Item State Model

Each item is tracked in memory as:

```python
{
	"item_id": {
		"is_available": bool,
		"added_to_cart": bool
	}
}
```

- `is_available=True` means the item was observed as in stock.
- `added_to_cart=True` means add-to-cart action has already been performed.

## Operational Notes

- Browser runs in non-headless mode by default (`headless=False` in scraper run).
- A 10-second wait is currently applied before browser shutdown in `finally`.
- Telegram sending is skipped (with warning logs) when token/chat ID is not configured.

## Troubleshooting

- Browser launch/connect issues:
	- Ensure Playwright Chromium is installed.
	- Ensure OS packages required by Chromium are present.
- No Telegram notifications:
	- Verify bot token and chat ID.
	- Confirm the bot can message the target chat.
- No items processed:
	- Check `WEBSITE_ITEMS` formatting.
	- Confirm selectors still match the target site HTML.

## Security Notes

- Keep credentials only in `.env` and never commit secrets.
- Rotate Telegram and website credentials if exposed.

## Recommending further reading on the topic:

- https://medium.com/@matthewkleinsmith/headful-playwright-with-wsl-4bf697a44ecf
- https://github.com/seleniumbase/SeleniumBase/blob/master/examples/cdp_mode/playwright/ReadMe.md
- https://www.youtube.com/watch?v=PnFD_gSmGUc