"""The rules of buying and selling. No drawing in here, so it can be tested."""
import random
import sqlite3
from pathlib import Path

CONDITIONS = (("Worn", 0.7), ("Good", 1.0), ("Like new", 1.3))
GOOD_BUY, FAIR_BUY = 0.8, 1.05      # of what it's worth


def load_items(path=None):
    path = Path(path or Path(__file__).resolve().parent / "sales.db")
    db = sqlite3.connect(f"{path.as_uri()}?mode=ro&immutable=1", uri=True)
    db.row_factory = sqlite3.Row
    try:
        return [dict(row) for row in db.execute("SELECT * FROM sold ORDER BY id")]
    finally:
        db.close()


def nice(amount):
    """A price somebody would really say."""
    step = 1 if amount < 30 else 5 if amount < 250 else 10 if amount < 1000 else 25
    return max(1, int(round(amount / step) * step))


def make_piece(item, rng=random, condition=None):
    """One real thing in the shop: an item from the database in some condition."""
    label, factor = condition or rng.choice(CONDITIONS)
    return {"id": item["id"], "condition": label, "value": max(2, round(item["median"] * factor)), "paid": 0}


def pick_for_seller(items, cash, rng=random, avoid=()):
    """Something the dealer can afford to make a good offer on."""
    can = [i for i in items if i["median"] * 1.3 * GOOD_BUY <= cash]
    fresh = [i for i in can if i["id"] not in avoid]
    return rng.choice(fresh or can or [min(items, key=lambda i: i["median"])])


def choices(value, rng=random):
    """Three prices, lowest first, and exactly one is a good offer."""
    def good():
        return nice(value * rng.uniform(0.5, 0.68))

    def low():
        return nice(value * rng.uniform(0.12, 0.24))

    pattern = rng.choice(("low good high", "good high higher", "lower low good"))
    for _ in range(100):
        prices = {
            "low good high": lambda: [low(), good(), nice(value * rng.uniform(1.3, 1.8))],
            "good high higher": lambda: [good(), nice(value * rng.uniform(1.2, 1.5)), nice(value * rng.uniform(1.9, 2.8))],
            "lower low good": lambda: [nice(value * rng.uniform(0.04, 0.09)), low(), good()],
        }[pattern]()
        if prices[0] < prices[1] < prices[2]:
            return prices
        if value < 25:
            pattern = "good high higher"        # too cheap for two silly low ones
    good_one = good()
    return [good_one, good_one * 2, good_one * 4]


def slider_top(value, cash, rng=random):
    """The end of the slider. It says nothing about the right place on it."""
    return max(10, min(nice(value * rng.uniform(1.5, 3.2)), int(cash)))


def judge(offer, value, floor):
    """What happens to an offer: refused, great, fair or overpaid."""
    if offer < value * floor:
        return "refused"
    if offer <= value * GOOD_BUY:
        return "great"
    return "fair" if offer <= value * FAIR_BUY else "overpaid"


def buyer_offer(value, rng=random):
    low, high = rng.choice(((0.35, 0.6), (0.85, 1.0), (1.1, 1.4)))
    return nice(value * rng.uniform(low, high))


def haggle(offer, rng=random):
    """A higher offer, or None when they walk out."""
    return max(offer + 1, nice(offer * rng.uniform(1.2, 1.4))) if rng.random() < 0.6 else None


def delivery_pay(fee, condition):
    """condition: 100 is not a scratch."""
    return round(fee * condition / 100) if condition >= 40 else -30


def rank(profit):
    for needed, name in ((1000, "Legend of the Auction House"), (650, "Master Dealer"),
                         (350, "Sharp-Eyed Dealer"), (100, "Flea Market Regular")):
        if profit >= needed:
            return name
    return "Junk Drawer Owner"
