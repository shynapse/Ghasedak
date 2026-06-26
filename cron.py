import random
import logging
import datetime
import requests
from config import POEMS, TOKEN, TEHRAN

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
    handlers=[
        logging.FileHandler("logs/bot.log", encoding="utf-8"),
        logging.StreamHandler()])
logger = logging.getLogger(__name__)



def send_message(chat_id: str, text: str) -> bool:
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    try:
        resp = requests.post(url, json={"chat_id": chat_id, "text": text}, timeout=10)
        if resp.ok:
            logger.info(f"Message sent to {chat_id}")
            return True
        else:
            logger.warning(f"Failed to send to {chat_id}: {resp.status_code} {resp.text}")
            return False
    except Exception as e:
        logger.error(f"Exception sending to {chat_id}: {e}", exc_info=True)
        return False


def load_active_subscribers() -> list[dict]:
    from db import get_all_active
    return get_all_active()


def send_daily_poems() -> None:
    try:
        subscribers = load_active_subscribers()
        if not subscribers:
            logger.info("No active subscribers found.")
            return

        if not POEMS:
            logger.warning("POEMS list is empty!")
            return

        tehran_now = datetime.datetime.now(TEHRAN)
        current_hour = tehran_now.hour
        valid_poems = [p for p in POEMS if p.strip()]
        if not valid_poems:
            logger.warning("No valid poems found!")
            return
        poem = random.choice(valid_poems)

        logger.info(
            f"Running daily poem at {tehran_now.strftime('%Y-%m-%d %H:%M:%S')} "
            f"(hour={current_hour})"
        )

        sent_count = 0
        for sub in subscribers:
            if sub["hour"] == current_hour:
                text = f"روز بخیر 🌸\n\n{poem}"
                if send_message(sub["chat_id"], text):
                    sent_count += 1

        logger.info(
            f"Daily poems sent to {sent_count}/{len(subscribers)} users at hour {current_hour}"
        )

    except Exception as e:
        logger.error(f"Error in send_daily_poems: {e}", exc_info=True)


if __name__ == "__main__":
    send_daily_poems()
