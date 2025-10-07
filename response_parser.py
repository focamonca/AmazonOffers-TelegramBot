# This function parses amazon response
def parse_response(response):
    items = response.search_result.items
    res_items = []

    for item_0 in items:
        it_parsed = {}

        if item_0 is not None:

            # if contains an image
            if (
                item_0.images is not None
                and item_0.images.primary is not None
                and item_0.images.primary.large is not None
            ):
                it_parsed["image"] = item_0.images.primary.large.url

            # if contains a description
            if (
                item_0.item_info is not None
                and item_0.item_info.features is not None
                and item_0.item_info.features.display_values is not None
            ):
                desc = ""
                tmp = item_0.item_info.features.display_values
                length = 0
                for el in tmp:
                    if length < 3:
                        desc += el
                        length += 1
                    else:
                        break
                if len(desc) > 24:
                    it_parsed["description"] = desc[0:24]

            # if contains price and/or offer price
            if (
                item_0.offers is not None
                and item_0.offers.listings is not None
                and len(item_0.offers.listings) > 0
            ):
                listing = item_0.offers.listings[0]

                if listing.is_buy_box_winner is not None:
                    it_parsed["off"] = listing.is_buy_box_winner

                price = listing.price if listing.price is not None else None

                if price is not None:
                    if price.display_amount is not None:
                        it_parsed["price"] = f"{price.display_amount}"

                    if price.amount is not None:
                        try:
                            it_parsed["price_amount"] = float(price.amount)
                        except (TypeError, ValueError):
                            pass

                    if price.savings is not None:
                        savings = price.savings

                        if savings.amount is not None:
                            it_parsed["savings"] = savings.amount

                            if "price_amount" in it_parsed:
                                try:
                                    original_price = float(it_parsed["price_amount"]) + float(savings.amount)
                                    it_parsed["original_price"] = f"{original_price:.2f}"
                                except (TypeError, ValueError):
                                    pass

                        if savings.percentage is not None:
                            it_parsed["savings_percentage"] = savings.percentage

            # get item id
            if item_0.asin is not None:
                it_parsed["id"] = item_0.asin

            # get item amazon url
            if item_0.detail_page_url is not None:
                it_parsed["url"] = item_0.detail_page_url

            # get item title
            if (
                item_0.item_info is not None
                and item_0.item_info.title is not None
                and item_0.item_info.title.display_value is not None
            ):
                it_parsed["title"] = item_0.item_info.title.display_value

            if (
                item_0.customer_reviews is not None
                and (
                    item_0.customer_reviews.count is not None
                    or item_0.customer_reviews.star_rating is not None
                )
            ):
                if item_0.customer_reviews.count is not None:
                    it_parsed["reviews_count"] = item_0.customer_reviews.count

                if item_0.customer_reviews.star_rating is not None:
                    try:
                        it_parsed["rating"] = float(item_0.customer_reviews.star_rating)
                    except (TypeError, ValueError):
                        pass

        res_items.append(it_parsed)
    return res_items
