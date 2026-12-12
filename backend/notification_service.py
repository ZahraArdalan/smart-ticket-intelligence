
import os
import logging

import requests
from dotenv import load_dotenv


# Load environment variables from .env
load_dotenv()

logger = logging.getLogger(__name__)


def send_telegram_notification(ticket) -> bool:
    """
    Send a Telegram notification to the admin
    whenever a new ticket is created.
    """

    # Read Telegram configuration
    bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")
    proxy = os.getenv("TELEGRAM_PROXY")

    # Check configuration
    if not bot_token or not chat_id:
        logger.error("Telegram configuration is incomplete.")
        return False

    # Telegram Bot API endpoint
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"

    # Build notification message
    message = (
        "🎫 New Ticket Created\n\n"
        f"Ticket ID: {ticket.id}\n"
        f"Subject: {ticket.subject}\n"
        f"Category: {ticket.category}\n"
        f"User Priority: {ticket.user_priority}\n"
        f"AI Predicted Priority: {ticket.ai_predicted_priority}\n"
        f"Status: {ticket.status}"
    )

    # Configure proxy if available
    proxies = None

    if proxy:
        proxies = {
            "http": proxy,
            "https": proxy,
        }

    try:
        # Create an HTTP session
        with requests.Session() as session:

            # Use only the explicitly configured proxy
            session.trust_env = False

            # Send notification
            response = session.post(
                url,
                data={
                    "chat_id": chat_id,
                    "text": message,
                },
                proxies=proxies,
                timeout=(10, 20),
            )

        # Check HTTP response
        response.raise_for_status()

        # Parse Telegram API response
        result = response.json()

        if not result.get("ok"):
            logger.error("Telegram API rejected the notification.")
            return False

        logger.info(
            "Telegram notification sent for ticket %s",
            ticket.id
        )

        return True

    except requests.RequestException as exc:
        # Avoid exposing the bot token in logs
        logger.error(
            "Telegram connection failed: %s",
            type(exc).__name__
        )
        return False

    except (ValueError, TypeError):
        logger.error("Invalid Telegram API response.")
        return False
0