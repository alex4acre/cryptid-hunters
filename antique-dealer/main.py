"""Going, Going, Gone Antiques: run the shop, then deliver the big things."""
import random

import art
import deals
import settings
import truck
from engine import GOLD, GREEN, GREY, H, INK, RED, W, WHITE, Engine, ExitGame, ToTitle
from shop import Shop, money


def new_week(items):
    clock = next(i for i in items if i["picture"] == "clock_grandfather")
    dresser = random.choice([i for i in items if i["heavy"] and i is not clock and 60 < i["median"] < 350])
    small = random.sample([i for i in items if not i["heavy"] and 25 < i["median"] < 110], 3)
    stock = []
    for item in (clock, dresser, *small):
        piece = deals.make_piece(item, random, ("Good", 1.0))
        piece["paid"] = deals.nice(piece["value"] * .5)
        stock.append(piece)
    return {"day": 1, "cash": settings.START_CASH, "stock": stock, "profit": 0}


def good_week(week, items):
    """Is this saved game still one we can play?"""
    ids = {i["id"] for i in items}
    try:
        return (1 <= week["day"] <= settings.DAYS and isinstance(week["cash"], int) and isinstance(week["profit"], int)
                and all(p["id"] in ids and p["value"] > 0 and p["paid"] >= 0 and p["condition"] for p in week["stock"]))
    except (KeyError, TypeError):
        return False


def title(g, items):
    """Returns what the player picks."""
    row, time = 0, 0.0
    shelf = random.sample(items, 8)
    options = (["Go on with the week"] if good_week(g.save.get("week"), items) else [])
    options += ["New week", "The big lift", "The delivery"]
    while True:
        time += g.frame()
        c = g.controls
        step = c.pressed("down") - c.pressed("up")
        if step:
            row = (row + step) % len(options)
            g.play("tick")
        if c.pressed("a"):
            g.play("yes")
            return options[row]
        g.screen.fill((128, 74, 62))
        g.screen.fill(art.WOOD_D, (0, 98, W, 6))
        g.screen.fill((96, 62, 48), (0, 104, W, H))
        for i, item in enumerate(shelf):
            g.screen.blit(art.item(item["picture"], 1), (4 + i * 48, 51))
        g.write("Going, Going, Gone", W // 2, 8, 40, GOLD, "center", INK)
        g.write("ANTIQUES", W // 2, 36, 20, WHITE, "center", INK)
        g.screen.blit(art.dealer("happy" if time % 4 < 1.2 else "calm", 1.6), (12, 104))
        for i, option in enumerate(options):
            y = 112 + i * 22
            if i == row:
                g.screen.fill(GOLD, (140, y - 3, 200, 20))
            g.write(option, 148, y, 20, INK if i == row else WHITE)
        best = g.save.get("best")
        g.write(f"Best week: {money(best)}" if isinstance(best, int) else "A: choose", 148, 200, 17, GOLD)


def report(g, heading, lines, mood):
    """A page to read, with the dealer beside it. A goes on."""
    time = 0.0
    while True:
        time += g.frame()
        if time > .5 and g.controls.pressed("a"):
            return
        g.screen.fill((96, 62, 48))
        g.panel(120, 14, 252, 188)
        g.screen.blit(art.dealer(mood, 1.8, "up" if mood == "happy" else "down"), (6, 86))
        g.write(heading, 246, 22, 26, RED, "center")
        y = 50
        for words, color in lines:
            y = g.wrapped(words, 132, y, 230, 20, color) + 5
        g.write("A: go on", 246, 185, 17, GREY, "center")


def delivery(g, items, state, order):
    """A truck job after closing time."""
    by_id = {i["id"]: i for i in items}
    if order:
        item = by_id[order["piece"]["id"]]
        report(g, "Delivery time!", [(f"You sold the {item['name'].lower()}.", INK),
                                     ("Now it has to get there in one piece!", INK),
                                     (f"Up to {money(settings.DELIVERY_FEE)} if there's not a scratch on it.", GREEN)], "calm")
    else:
        item = random.choice([i for i in items if i["heavy"]])
        report(g, "A moving job!", [(f"A neighbor needs help with a {item['name'].lower()}.", INK),
                                    (f"Up to {money(settings.DELIVERY_FEE)} if there's not a scratch on it.", GREEN)], "calm")
    condition = truck.deliver(g, item)
    pay = deals.delivery_pay(settings.DELIVERY_FEE, condition)
    state["cash"] = max(0, state["cash"] + pay)
    state["profit"] += pay
    g.play("cash" if pay > 0 else "no")
    lines = [(f"It arrived {condition}% fine.", INK),
             (f"They paid you {money(pay)}." if pay > 0 else f"Repairs cost you {money(-pay)}.", GREEN if pay > 0 else RED)]
    report(g, "Delivered!" if condition >= 40 else "Oh dear...", lines, "happy" if condition >= 70 else "wow" if pay > 0 else "sad")


def week(g, items, state):
    while state["day"] <= settings.DAYS:
        if state["cash"] < 40:
            state["cash"] += 40
            report(g, "Lucky find!", [("You found $40 in an old sofa.", GREEN)], "wow")
        g.store(week=state)
        shop = Shop(g, items, state)
        before = state["profit"]
        shop.play()
        good = sum(d["verdict"] in ("great", "sold", "kept") for d in shop.deals)
        lines = [(f"Good calls: {good} of {len(shop.deals)}", INK),
                 (f"Made on sales: {money(state['profit'] - before)}", GREEN if state["profit"] >= before else RED),
                 (f"In the till: {money(state['cash'])}", INK), (f"Things in the shop: {len(state['stock'])}", INK)]
        if shop.hearts <= 0:
            lines.insert(0, ("Too many people walked out, so you closed early.", RED))
        report(g, f"End of day {state['day']}", lines, "happy" if good * 2 > len(shop.deals) else "calm")
        job = shop.delivery or (state["day"] % 2 == 1)
        state["day"] += 1               # so a delivery isn't lost or repeated when it's turned off
        if state["day"] <= settings.DAYS:
            g.store(week=state)
        if job:
            delivery(g, items, state, shop.delivery)
    old = g.save.get("best")
    best = not isinstance(old, int) or state["profit"] > old
    g.store(week=None, best=state["profit"] if best else old)
    report(g, "What a week!", [(f"You made {money(state['profit'])}.", GREEN if state["profit"] > 0 else RED),
                               (deals.rank(state["profit"]), INK), ("That's your best week ever!" if best else f"Your best: {money(old)}", RED)],
           "happy" if state["profit"] > 0 else "sad")


def main():
    g, items = Engine(), deals.load_items()
    while True:
        try:
            choice = title(g, items)
            if choice == "New week":
                week(g, items, new_week(items))
            elif choice == "Go on with the week":
                week(g, items, g.save["week"])
            elif choice == "The big lift":
                bumps = truck.Bumps(g)
                truck.big_lift(g, random.choice([i for i in items if i["heavy"]]), bumps)
                report(g, "In the truck!", [(f"It's {bumps.condition}% fine.", INK)], "happy" if bumps.condition > 60 else "sad")
            else:
                bumps = truck.Bumps(g)
                truck.drive(g, bumps)
                report(g, "You're there!", [(f"The load is {bumps.condition}% fine.", INK)], "happy" if bumps.condition > 60 else "sad")
        except ToTitle:
            pass


if __name__ == "__main__":
    try:
        main()
    except ExitGame:
        pass
