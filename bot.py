from typing import Any, Dict, List
import time
from datetime import datetime
import random
from consts import *
import logging

import telegram
from amazon_api import search_items
from create_messages import create_item_html

logging.basicConfig(level=logging.INFO)

# ********** Author: Samir Salman **********


# Search keywords definition
"""
A dictionary with {CATEGORY_NAME: [<LIST OF THE CATEGORY KEYWORDS>]}
"""

categories = {
    "Electronics": [
        "Televisori",
    ]
}


def is_active() -> bool:
    now = datetime.now().time()
    return MIN_HOUR < now.hour < MAX_HOUR


def send_consecutive_messages(list_of_struct: List[str]) -> None:
    bot.send_message(
        chat_id=CHANNEL_NAME,
        text=list_of_struct[0],
        reply_markup=list_of_struct[1],
        parse_mode=telegram.ParseMode.HTML,
    )

    bot.send_message(
        chat_id=CHANNEL_NAME,
        text=list_of_struct[2],
        reply_markup=list_of_struct[3],
        parse_mode=telegram.ParseMode.HTML,
    )
    return list_of_struct[4:]


def filter_items(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Filter items according to the configured thresholds."""

    filtered: List[Dict[str, Any]] = []

    for item in items:
        if "price" not in item:
            continue

        price = item.get("price_amount")

        if price is None:
            continue

        try:
            price_value = float(price)
        except (TypeError, ValueError):
            continue

        if price_value < PRICE_MIN or price_value > PRICE_MAX:
            continue

        reviews_raw = item.get("reviews_count")
        try:
            reviews = int(reviews_raw)
        except (TypeError, ValueError):
            continue

        if reviews < MIN_REVIEWS:
            continue

        rating_raw = item.get("rating")
        try:
            rating = float(rating_raw)
        except (TypeError, ValueError):
            continue

        if rating < MIN_RATING:
            continue

        discount = item.get("savings_percentage")
        if discount is None:
            savings_amount = item.get("savings")
            original_price = item.get("original_price")
            try:
                if savings_amount is not None and original_price is not None:
                    discount = (float(savings_amount) / float(original_price)) * 100
            except (TypeError, ValueError, ZeroDivisionError):
                discount = None

        if discount is None:
            continue

        try:
            discount_value = float(discount)
        except (TypeError, ValueError):
            continue

        if discount_value < MIN_PERCENT_OFF:
            continue

        if "savings_percentage" not in item:
            item["savings_percentage"] = round(discount_value, 2)

        filtered.append(item)

    return filtered


# run bot function
def run_bot(bot: telegram.Bot, categories: Dict[str, List[str]]) -> None:
    # start loop
    while True:
        try:
            items_full = []
            # iterate over keywords
            for category in categories:
                for keyword in categories[category]:
                    # iterate over pages
                    for page in range(1, 10):
                        items = search_items(keyword, category, item_page=page)
                        # api time limit for another http request is 1 second
                        time.sleep(1)
                        items_full.extend(items)

            logging.info(f'{5 * "*"} Requests Completed {5 * "*"}')

            items_full = filter_items(items_full)

            if not items_full:
                logging.info(f'{5 * "*"} No items match the configured filters {5 * "*"}')
                time.sleep(60 * PAUSE_MINUTES)
                continue

            # shuffling results times
            random.shuffle(items_full)

            # creating html message, you can find more information in create_messages.py
            res = create_item_html(items_full)

            # while we have items in our list
            while len(res) > 3:

                # if bot is active
                if is_active():
                    try:
                        # Sending two consecutive messages
                        logging.info(f'{5 * "*"} Sending posts to channel {5 * "*"}')
                        res = send_consecutive_messages(res)

                    except Exception as e:
                        logging.info(e)
                        res = res[4:]
                        continue

                    # Sleep for PAUSE_MINUTES
                    time.sleep(60 * PAUSE_MINUTES)

                else:
                    # if bot is not active
                    logging.info(
                        f'{5 * "*"} Inactive Bot, between  {MIN_HOUR}AM and {MAX_HOUR}PM {5 * "*"}'
                    )
                    time.sleep(60 * 5)

        except Exception as e:
            logging.info(e)


if __name__ == "__main__":
    # Create the bot instance
    bot = telegram.Bot(token=TOKEN)
    # running bot
    run_bot(bot=bot, categories=categories)
