from telegram import InlineKeyboardButton, InlineKeyboardMarkup
import random

# This function allow us to create an HTML message to send
# You can edit all fields of message using HTML syntax

def create_item_html(items):
    response = []
    print(f'{5 * "*"} Creating post {5 * "*"}')

    # Shuffling items
    random.shuffle(items)

    # Iterate over items
    for item in items:
        # If item has an active offer
        if (
            'off' in item
            and 'title' in item
            and 'url' in item
            and 'image' in item
        ):
            # Creating buy button
            keyboard = [
                [InlineKeyboardButton("🛒 Acquista ora 🛒", callback_data='buy', url=item["url"])],
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)

            # Creating message body

            html = ""
            html += f"🎁 <b>{item['title']}</b> 🎁\n\n"

            if 'description' in list(item.keys()):
                html += f"{item['description']}\n"

            html += f"<a href='{item['image']}'>&#8205</a>\n"

            if 'savings' in item and 'original_price' in item:
                html += f"❌ Non più: {item['original_price']}€ ❌\n\n"

            html += f"💰 <b>Al prezzo di: {item['price']}</b> 💰\n\n"

            if 'savings' in item:
                try:
                    savings_value = float(item['savings'])
                except (TypeError, ValueError):
                    savings_value = item['savings']

                if isinstance(savings_value, (int, float)):
                    savings_text = f"{savings_value:.2f}"
                else:
                    savings_text = savings_value

                html += f"✅ <b>Risparmi: {savings_text}€</b> ✅\n"

            if 'savings_percentage' in item:
                html += f"📉 Sconto: {item['savings_percentage']}%\n"

            if 'rating' in item and 'reviews_count' in item:
                try:
                    rating_value = float(item['rating'])
                except (TypeError, ValueError):
                    rating_value = None

                if rating_value is not None:
                    html += f"⭐ Valutazione: {rating_value:.1f} ({item['reviews_count']} recensioni)\n"

            html += "\n"

            html += f"<b><a href='{item['url']}'></a></b>"

            response.append(html)
            response.append(reply_markup)
    return response
